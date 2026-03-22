# Simulador de Examen de Manejo MTC

Este proyecto consta de dos partes:
1. Un script en Python que procesa un Balotario de Preguntas en formato PDF y extrae todas las preguntas, opciones y **sus respectivas imágenes** en una base de datos SQLite.
2. Una aplicación web de simulación creada con Astro y FastAPI que toma aleatoriamente 40 preguntas para que el usuario practique en un entorno moderno y escalable.

## Requisitos

- Python 3.10+
- Bun (para el frontend en Astro)
- El archivo PDF del balotario en la raíz del proyecto.

---

## 🏗 Cómo actualizar o limpiar la Base de Datos con un nuevo PDF

Si el MTC actualiza el balotario con nuevas preguntas, puedes limpiar la base de datos y volver a extraer todo fácilmente:

1. Reemplaza el archivo PDF en la raíz del proyecto asegurándote de que tenga el nombre `Balotario de preguntas para examen de clase A, categoría I..pdf` (o modifica el nombre en el archivo `extract_pdf.py`).
2. Abre tu terminal y activa el entorno virtual de Python:
   ```bash
   .\venv\Scripts\Activate.ps1
   # o en linux/mac: source venv/bin/activate
   ```
3. Ejecuta el script de extracción:
   ```bash
   python extract_pdf.py
   ```
   > **Nota:** El script automáticamente eliminará la base de datos `questions.db` antigua, creará una nueva, y extraerá las imágenes en la carpeta `images/`.

---

## 🚀 Cómo levantar el proyecto Web (Modo Desarrollo)

Para usar el simulador, necesitas correr tanto el **backend** (que proporciona la base de datos y las imágenes) como el **frontend** (la interfaz de usuario).

### 1. Levantar el Backend (FastAPI)
Abre una terminal en la raíz del proyecto:
```bash
.\venv\Scripts\Activate.ps1
cd backend
uvicorn main:app --port 8000
```
*El backend estará disponible en `http://localhost:8000`*

### 2. Levantar el Frontend (Astro)
Abre **otra** terminal en la raíz del proyecto:
```bash
cd frontend
bun install  # solo la primera vez o si hay nuevas dependencias
bun run dev --port 4321
```
*El frontend estará disponible en `http://localhost:4321`*

Abre tu navegador en `http://localhost:4321` y dale a "Iniciar Prueba".
