# FitPragmatic V5

Incluye:
- perfiles locales de prueba
- frase/idea estoica diaria personalizada por usuario y mood
- 80 paráfrasis estoicas
- colecciones por autor
- XP, logros, títulos y temas desbloqueables
- rachas y pausas justificadas
- tarjeta amarilla por 2+ ausencias consecutivas sin justificar
- retos de vuelta seguros (sin sprints ni series duras como castigo)
- sección Aprende y biblioteca inicial de libros
- toda la nutrición y entrenamiento de V4

Ejecutar:
    py -m streamlit run app.py

Los perfiles locales se guardan en:
    data/usuarios_locales.json

Esto NO es autenticación real multiusuario. Para publicación con cuentas,
amigos y grupos hay que pasar los datos de usuario a una base de datos
y autenticación (siguiente fase).
