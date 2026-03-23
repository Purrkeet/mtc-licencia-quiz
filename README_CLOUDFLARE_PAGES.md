# Guía de Despliegue en Producción (Cloudflare Pages)

Esta guía detalla cómo desplegar el Simulador de Examen de Manejo en **Cloudflare Pages**, lo cual es **100% gratuito** y no requiere ningún servidor ni mantenimiento.

Dado que hemos transformado el simulador en una aplicación estática (gracias a que extrajimos todo el PDF directamente a `questions.json` en Astro), Cloudflare Pages es la plataforma perfecta.

## Prerrequisitos
1. Tener tu código subido a un repositorio en **GitHub** o **GitLab**.
2. Una cuenta en **Cloudflare** con tu dominio (`a.nom.pe`) configurado allí.

---

## Pasos para Desplegar

1. **Ingresa a Cloudflare:**
   - Ve a la sección **Workers & Pages** en el menú lateral izquierdo.
   - Haz clic en **Create application** y selecciona la pestaña **Pages**.

2. **Conecta tu Repositorio:**
   - Haz clic en **Connect to Git**.
   - Autoriza a Cloudflare para acceder a tu cuenta de GitHub/GitLab.
   - Selecciona el repositorio de este proyecto (ej. `BreveteTest`).

3. **Configura el Build (Compilación):**
   - **Project name:** `simulador-mtc` (o el nombre que prefieras).
   - **Production branch:** `main` (o `master`).
   - **Framework preset:** Selecciona **Astro**.
   - **Build command:** `bun run build` (Si Cloudflare no te permite usar bun directamente, usa `npm run build` o `pnpm run build` si los tienes en tu `package.json`, Astro lo maneja automático). *Nota: Por defecto el preset Astro pondrá `npm run build`, eso está perfecto.*
   - **Build output directory:** `dist`
   - **Root directory (IMPORTANTE):** Escribe `frontend` (ya que el proyecto web está dentro de la carpeta frontend).

4. **Despliega:**
   - Haz clic en **Save and Deploy**.
   - Cloudflare descargará tu código, instalará las dependencias de Astro, generará los archivos estáticos y los publicará en una URL gratuita como `simulador-mtc.pages.dev`.

---

## Configurar tu subdominio personalizado (`licenci.a.nom.pe`)

Una vez que el proyecto termine de compilarse exitosamente:

1. Ve a los detalles de tu nuevo proyecto en la pestaña **Workers & Pages**.
2. Dale clic a la pestaña **Custom Domains** (Dominios Personalizados).
3. Haz clic en **Set up a custom domain**.
4. Escribe exactamente: `licenci.a.nom.pe` y dale a continuar.
5. Cloudflare detectará automáticamente que el dominio `a.nom.pe` está bajo tu control y te pedirá confirmar la creación de un registro `CNAME` que apunte el subdominio hacia tu nueva web de Pages.
6. Acepta y espera un par de minutos a que se genere el certificado SSL gratuito.

¡Listo! Tu simulador estará en vivo de manera permanente, soportará millones de visitas al mes sin caídas y **costará $0**. No necesitas preocuparte de VPS, `.env`, ni NGINX.

---

## ⚡ Método Avanzado: Despliegue Manual con Wrangler CLI

Si no deseas depender de GitHub para cada pequeño cambio o simplemente prefieres subir los cambios rápidamente desde tu terminal local, puedes usar `wrangler` (la herramienta oficial de Cloudflare).

1. Abre la terminal en la carpeta `frontend/`.
2. Ejecuta una sola vez el comando de inicio de sesión:
   ```bash
   bunx wrangler login
   ```
   *(Esto abrirá tu navegador para que inicies sesión en tu cuenta de Cloudflare y des los permisos).*
3. A partir de ahora, **cada vez que hagas un cambio en el código** y quieras publicarlo, solo debes ejecutar:
   ```bash
   bun run deploy
   ```

Este comando (que ya pre-configuré en tu `package.json`) va a:
- Compilar automáticamente la última versión optimizada del sitio en la carpeta `dist/`.
- Subir esa carpeta `dist/` a tu panel de Cloudflare bajo el proyecto `simulador-mtc`.
- Devolverte instantáneamente la URL en tu propia terminal confirmando el éxito.
