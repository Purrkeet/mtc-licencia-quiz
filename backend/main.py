from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import random
import os

app = FastAPI()

# Allow CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the images from the root directory's images folder
# Assuming backend/main.py and root/images/
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
images_dir = os.path.join(base_dir, "images")
db_path = os.path.join(base_dir, "questions.db")

app.mount("/api/images", StaticFiles(directory=images_dir), name="images")

def get_db_connection():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/api/questions")
def get_questions():
    conn = get_db_connection()
    c = conn.cursor()
    # Fetch all questions and then pick 40 random ones to ensure true randomness without SQLite random() overhead
    # though SQLite ORDER BY RANDOM() LIMIT 40 is perfectly fine for 200 rows.
    c.execute("SELECT * FROM questions ORDER BY RANDOM() LIMIT 40")
    rows = c.fetchall()
    conn.close()
    
    questions = []
    for row in rows:
        questions.append(dict(row))
        
    return {"questions": questions}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
