import fitz
doc = fitz.open('Balotario de preguntas para examen de clase A, categoría I..pdf')
with open('q111.txt', 'w', encoding='utf-8') as f:
    for p in doc:
        text = p.get_text()
        if '\n111 \n' in text or '\n111\n' in text or text.startswith('111'):
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if line.strip() == '111':
                    f.write(f"--- Q111 Found ---\n")
                    for j in range(i, i+30):
                        if j < len(lines):
                            f.write(repr(lines[j]) + '\n')
                    break
