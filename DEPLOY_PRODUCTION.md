# Guía de Despliegue en Producción (licenci.a.nom.pe)

Esta guía detalla cómo desplegar el Simulador de Examen de Manejo (Backend en Python/FastAPI + Frontend en Astro/Bun) en un servidor VPS usando Cloudflare para la gestión del dominio.

## 1. Configuración de DNS en Cloudflare

1. Ingresa a tu panel de **Cloudflare** y selecciona tu dominio `a.nom.pe`.
2. Ve a la pestaña **DNS > Records**.
3. Haz clic en **Add record**:
   - **Type**: `A`
   - **Name**: `licenci`
   - **IPv4 address**: `[LA_IP_DE_TU_SERVIDOR_VPS]`
   - **Proxy status**: Activado (Nube naranja ☁️) - *Esto te proveerá SSL gratuito y protección DDoS.*
4. En la pestaña **SSL/TLS**, asegúrate de que el modo esté en **Full** o **Flexible**.

---

## 2. Preparación del Servidor (VPS Ubuntu/Debian)

Conéctate a tu servidor por SSH e instala los requerimientos básicos (Python, Bun, Nginx):

```bash
# Actualizar sistema e instalar dependencias de Python y Nginx
sudo apt update && sudo apt upgrade -y
sudo apt install python3 python3-venv python3-pip nginx -y

# Instalar Bun
curl -fsSL https://bun.sh/install | bash
source ~/.bashrc
```

## 3. Clonar el Proyecto y Variables de Entorno (.env)

Sube tu código al servidor (o clónalo desde GitHub) a una carpeta, por ejemplo `/var/www/brevete-test`.

Por seguridad, crearenos un archivo `.env` en el backend para almacenar información sensible (como posibles contraseñas futuras, o configuración CORS).

```bash
cd /var/www/brevete-test/backend
nano .env
```
Añade lo siguiente (luego presiona `Ctrl+X`, `Y`, `Enter` para guardar):
```ini
# .env
DOMAIN=licenci.a.nom.pe
CORS_ORIGINS=https://licenci.a.nom.pe
DB_PATH=../questions.db
```

Asegúrate de que este archivo no suba al repositorio agregándolo al `.gitignore`:
```bash
echo ".env" >> ../.gitignore
```

---

## 4. Desplegar el Backend (FastAPI)

Vamos a configurar el backend para que corra en el puerto `8000` de forma persistente. Podemos usar PM2 o systemd (aquí usamos PM2 con Bun, o simplemente un servicio de sistema). Para simplificar, usemos `pm2`:

```bash
# Instalar PM2 globalmente usando Bun
bun install -g pm2

cd /var/www/brevete-test
# Crear entorno virtual e instalar dependencias
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn pydantic

cd backend
# Iniciar el backend con PM2
pm2 start "uvicorn main:app --host 127.0.0.1 --port 8000" --name "brevete-backend"
```

---

## 5. Desplegar el Frontend (Astro + Bun)

Como Astro genera un sitio estático por defecto (SSG), la forma más rápida y segura de publicarlo es compilando (build) el frontend para que Nginx lo sirva directamente a la máxima velocidad.

Primero, debes decirle al frontend a dónde apuntar para la API. En local apuntaba a `http://localhost:8000`. En producción apuntaremos a `/api`.

1. **Editar las llamadas a la API** en el frontend (ej. `src/pages/index.astro`). En lugar de `http://localhost:8000/api/questions`, cámbialo a `/api/questions`. Haz lo mismo para las imágenes (`/api/images/...`).
*(Nota: Si quieres hacer esto dinámico en Astro, puedes usar variables de entorno `PUBLIC_API_URL`)*.

2. **Compilar el proyecto**:
```bash
cd /var/www/brevete-test/frontend
bun install
bun run build
```
Esto generará una carpeta `dist/` con el sitio web listo.

---

## 6. Configurar el Proxy Inverso (NGINX)

Nginx actuará como el portero de tu dominio `licenci.a.nom.pe`. Servirá la carpeta estática del frontend al entrar a `/` y re-dirigirá las peticiones de `/api` hacia tu backend Python (puerto 8000).

Crea la configuración para Nginx:

```bash
sudo nano /etc/nginx/sites-available/brevete
```

Pega esta configuración exacta:

```nginx
server {
    listen 80;
    server_name licenci.a.nom.pe;

    # 1. Servir Frontend estático compilado
    root /var/www/brevete-test/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    # 2. Redirigir peticiones API al backend de Python
    location /api/ {
        proxy_pass http://127.0.0.1:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Habilita el sitio y reinicia Nginx:

```bash
sudo ln -s /etc/nginx/sites-available/brevete /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Opcional: Proteger el backend (`.env`)
Ya que definimos el `.env`, dentro de `main.py` de Python puedes usar la librería `python-dotenv` para leer los origenes permitidos y configurar tu middleware de CORS adecuadamente para que solo tu dominio web pueda solicitar la API de SQLite.
