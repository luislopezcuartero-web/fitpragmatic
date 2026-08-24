# Publicar FitPragmatic V9

## Estado actual
La aplicación está preparada para desplegarse en Streamlit Community Cloud.

## Importante antes de abrirla al público
Los perfiles, el foro y las fotos siguen teniendo un modo local basado en archivos JSON.
Ese modo es correcto para desarrollo, pero NO es el backend definitivo para muchos usuarios.

Para cuentas reales, amigos, foro persistente y fotos:
1. Supabase Auth para registro/login.
2. PostgreSQL de Supabase para perfiles, grupos y foro.
3. Supabase Storage para avatares.
4. Row Level Security (RLS).

Se incluye `supabase_schema.sql` como punto de partida.

## Publicación de la interfaz
1. Sube esta carpeta a un repositorio de GitHub.
2. En Streamlit Community Cloud, crea una app desde el repositorio.
3. Selecciona `app.py` como entrypoint.
4. Elige un subdominio, por ejemplo `fitpragmatic.streamlit.app` si está disponible.
5. Deploy.

## Antes del lanzamiento público
- Conectar Supabase.
- Política de privacidad.
- Términos de uso y normas del foro.
- Sistema de moderación y reporte.
- Pruebas desde móvil.
