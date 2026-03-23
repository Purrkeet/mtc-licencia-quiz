import fitz  # PyMuPDF
import sqlite3
import os
import re
import json

front_dir = os.path.join('frontend', 'public')
os.makedirs(os.path.join(front_dir, 'images'), exist_ok=True)

def create_db():
    if os.path.exists('questions.db'):
        os.remove('questions.db')
    conn = sqlite3.connect('questions.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE questions (
            id INTEGER PRIMARY KEY,
            materia TEXT,
            clase TEXT,
            tema TEXT,
            pregunta TEXT,
            alt_a TEXT,
            alt_b TEXT,
            alt_c TEXT,
            alt_d TEXT,
            respuesta TEXT,
            imagen_path TEXT
        )
    ''')
    conn.commit()
    return conn

def extract_data(pdf_path, conn):
    doc = fitz.open(pdf_path)
    c = conn.cursor()
    
    # We will process page by page.
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # 1. Extract Images and their Y-coordinates
        page_images = []
        for img_info in page.get_images(full=True):
            xref = img_info[0]
            rects = page.get_image_rects(xref)
            if rects:
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                # Save image to disk in frontend/public/images
                img_filename = f"image_p{page_num}_{xref}.{image_ext}"
                img_path = os.path.join(front_dir, 'images', img_filename)
                with open(img_path, "wb") as f:
                    f.write(image_bytes)
                
                page_images.append({
                    'y0': rects[0].y0,
                    'path': img_filename  # we only save the basename in DB/JSON
                })
        
        page_images.sort(key=lambda x: x['y0'])
        
        # 2. Extract Text Blocks (Do not sort! Default order respects columns correctly)
        blocks = page.get_text("blocks")
        
        questions_on_page = []
        current_q = None
        
        for block in blocks:
            text = block[4].strip()
            y0 = block[1]
            
            if "LICENCIA DE CONDUCIR" in text or "BALOTARIO DE PREGUNTAS" in text or "DE CLASE A - CATEGORÍA" in text:
                continue
            if text.startswith("Nº\nTIPO DE\nMATERIA"):
                continue
            if not text:
                continue
                
            lines = text.split('\n')
            first_line = lines[0].strip()
            
            if first_line.isdigit() and len(first_line) < 4:
                # New Question starts
                if current_q:
                    # Clean up texts
                    clean_dict(current_q)
                    questions_on_page.append(current_q)
                
                current_q = {
                    'id': int(first_line),
                    'y0': y0,
                    'materia': '', 'clase': '', 'tema': '', 'pregunta': '',
                    'alt_a': '', 'alt_b': '', 'alt_c': '', 'alt_d': '',
                    'respuesta': '', 'imagen_path': None
                }
                parse_block(text, current_q)
            else:
                if current_q:
                    parse_block(text, current_q)
                    
        # Append the last question on the page
        if current_q:
            clean_dict(current_q)
            questions_on_page.append(current_q)
            
        # 3. Associate Images with Questions
        first_q_y0 = questions_on_page[0]['y0'] if questions_on_page else 9999
        
        for img in page_images:
            img_y0 = img['y0']
            
            # Skip header images ONLY on the first page (MTC logo)
            if page_num == 0 and img_y0 < first_q_y0:
                import shutil
                shutil.copy(os.path.join(front_dir, 'images', img['path']), os.path.join(front_dir, 'images', 'logo_mtc.' + img['path'].split('.')[-1]))
                continue
            
            assigned_q = None
            for q in questions_on_page:
                if q['y0'] > img_y0:
                    assigned_q = q
                    break
            # Fallback: if the image is below all questions, assign to the last one
            if not assigned_q and questions_on_page:
                assigned_q = questions_on_page[-1]
            if assigned_q:
                if assigned_q['imagen_path']:
                    assigned_q['imagen_path'] += "," + img['path']
                else:
                    assigned_q['imagen_path'] = img['path']
                    
        # Save all questions for this page
        for q in questions_on_page:
            c.execute('''
                INSERT OR REPLACE INTO questions (id, materia, clase, tema, pregunta, alt_a, alt_b, alt_c, alt_d, respuesta, imagen_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                q['id'], q['materia'], q['clase'], q['tema'], q['pregunta'],
                q['alt_a'], q['alt_b'], q['alt_c'], q['alt_d'], q['respuesta'], q['imagen_path']
            ))
            
    conn.commit()

    # Generate JSON equivalent of the DB for full static frontend use
    c.execute("SELECT * FROM questions")
    rows = c.fetchall()
    q_list = [dict(zip([column[0] for column in c.description], row)) for row in rows]
    
    with open(os.path.join(front_dir, 'questions.json'), 'w', encoding='utf-8') as f:
        json.dump({"questions": q_list}, f, ensure_ascii=False, indent=2)

def parse_block(text, q):
    lines = text.split('\n')
    for i, line in enumerate(lines):
        line = line.strip()
        if not line: continue
        if line == str(q['id']) and i == 0:
            continue
            
        if line == "Materias": q['materia'] += line + " "
        elif line == "generales": q['materia'] += line
        elif line == "AI": q['clase'] = line
        elif line.startswith("Reglamento") or line.startswith("Manual") or line.startswith("Control") or line.startswith("Primeros") or line.startswith("Infracciones"):
            q['tema'] += line + " "
        elif line.startswith("a)"): q['alt_a'] = line
        elif line.startswith("b)"): q['alt_b'] = line
        elif line.startswith("c)"):
            if " d) " in line:
                parts = line.split(" d) ")
                q['alt_c'] = parts[0].strip()
                q['alt_d'] = "d) " + parts[1].strip()
            else:
                q['alt_c'] = line
        elif line.startswith("d)"): q['alt_d'] = line
        elif line in ['a', 'b', 'c', 'd'] and len(line) == 1: q['respuesta'] = line
        else:
            if not q['alt_a']:
                q['pregunta'] += line + " "
            elif not q['alt_b'] and q['alt_a']:
                q['alt_a'] += " " + line
            elif not q['alt_c'] and q['alt_b']:
                q['alt_b'] += " " + line
            elif not q['alt_d'] and q['alt_c']:
                q['alt_c'] += " " + line
            elif q['alt_d'] and not q['respuesta']:
                q['alt_d'] += " " + line

def clean_dict(q):
    for k, v in q.items():
        if isinstance(v, str):
            q[k] = v.strip()

if __name__ == "__main__":
    conn = create_db()
    pdf_file = "Balotario de preguntas para examen de clase A, categoría I..pdf"
    print("Extracting data and images to frontend/public/...")
    extract_data(pdf_file, conn)
    print("Done. Generated questions.json and images.")
