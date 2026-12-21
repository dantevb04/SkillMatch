# SkillMatch

SkillMatch conecta candidatos con vacantes y permite a las empresas publicar ofertas, revisar postulaciones y actualizar su estado. La compatibilidad se calcula a partir del perfil profesional, las habilidades y las preferencias del candidato.

## Tecnologías

- Interfaz: Astro y TypeScript.
- API: Django REST Framework y JWT.
- Persistencia: PostgreSQL.

## Preparar el entorno

1. Instala Node.js, Python y PostgreSQL.
2. Desde la raíz, instala las dependencias del frontend con `npm install`.
3. Desde `backend`, crea y activa el entorno virtual e instala las dependencias:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

4. Crea `backend/.env` a partir de `backend/.env.example` y configura la clave secreta y los datos de PostgreSQL. Para usar SkillMatch Orienta, añade `GEMINI_API_KEY=tu_clave` con una clave de Google AI Studio. La clave se usa solo en Django; nunca la pongas en el `.env` público de Astro. El modelo predeterminado es `gemini-3.8-flash` y el límite inicial es de 12 solicitudes por cuenta por hora.
5. Crea el archivo `.env` del frontend a partir de `.env.example` si la API no está en `http://127.0.0.1:8000/api`.
6. Desde `backend`, ejecuta `python manage.py migrate`.

## Iniciar la aplicación

En una terminal, desde `backend` y con el entorno virtual activo, inicia Django con `python manage.py runserver`. En otra terminal, desde la raíz, inicia Astro en segundo plano con `npx astro dev --background`. Astro muestra la dirección local del sitio; la API usa la dirección indicada por `PUBLIC_API_BASE_URL`.

Para detener o consultar el servidor de Astro, ejecuta `npx astro dev stop`, `npx astro dev status` o `npx astro dev logs` desde la raíz del proyecto.

## Funciones principales

- Registro e inicio de sesión para candidatos y reclutadores.
- Edición del perfil, búsqueda y filtros de ofertas, afinidad, empleos guardados y postulaciones.
- Panel de empresas con publicación de vacantes y gestión de postulaciones recibidas.
- Notificaciones persistentes para nuevas postulaciones y cambios de estado, con opciones para marcar como leídas y eliminarlas.
- Historial de postulaciones: las anuladas permanecen visibles; solo ellas pueden ocultarse del historial personal y una nueva postulación crea un registro separado.
- Orientación profesional con Gemini para vacantes activas, habilidades, currículum y práctica de entrevistas. La conversación no se guarda en SkillMatch; se envía a Google junto con los datos profesionales necesarios para responder.

## Comprobaciones

- Frontend: `npm run build`.
- Backend: `python manage.py check` y `python manage.py test` desde `backend`.

Con el entorno virtual activo, desde `backend`, ejecuta `python manage.py check` y `python manage.py test`. Django y la base PostgreSQL deben estar disponibles antes de probar los endpoints.

Las pruebas de Django usan una base de datos de prueba separada. No apuntes `TEST` a una base de datos con información que quieras conservar.

## Despliegue

El frontend Astro se despliega desde la raíz del repositorio en Vercel. El backend Django se despliega como un segundo proyecto Vercel, usando `backend` como directorio raíz. Vercel detecta Django desde `manage.py` y sirve los estáticos al definir `STATIC_ROOT`.

1. Crea una base PostgreSQL administrada con Neon desde **Storage** en Vercel y conéctala al proyecto backend. Si quieres evitar cargos, selecciona el plan gratuito. La integración agrega `DATABASE_URL` (pooler) y `DATABASE_URL_UNPOOLED` (migraciones) como variables protegidas.
2. En el proyecto backend, define `SECRET_KEY` como valor secreto aleatorio, `DEBUG=False`, `FRONTEND_URL=https://skill-match-beta-three.vercel.app`, `CORS_ALLOWED_ORIGINS` y `CSRF_TRUSTED_ORIGINS` con ese mismo origen, además de `SECURE_SSL_REDIRECT=True`, `SECURE_HSTS_SECONDS=31536000`, `SESSION_COOKIE_SECURE=True` y `CSRF_COOKIE_SECURE=True`. `ALLOWED_HOSTS` incorpora los dominios de Vercel automáticamente.
3. Añade `GEMINI_API_KEY` solo al proyecto backend como variable secreta. No la añadas al proyecto Astro. `GEMINI_MODEL` y `GEMINI_REQUESTS_PER_HOUR` pueden conservar sus valores predeterminados.
4. El comando de `pyproject.toml` ejecuta las migraciones contra la URL directa de Neon. La API usa la URL agrupada y desactiva los cursores del lado del servidor para PgBouncer.
5. Cuando el backend tenga un dominio `*.vercel.app`, configura `PUBLIC_API_BASE_URL=https://<dominio-backend>/api` en el proyecto Astro y redepliega el frontend.

No uses una base gratuita de Render para conservar datos a largo plazo: sus bases gratuitas caducan a los 30 días. Neon ofrece un plan sin costo con límites de uso propios.
