# TechStore

Este proyecto es una tienda web que funciona con:
- backend en Python y Flask
- frontend en HTML/CSS/JavaScript
- chat inteligente con la API de Gemini
- entrada y salida de voz en el navegador

## Qué debes tener antes

- Python 3.10 o superior instalado
- Navegador moderno (Chrome recomendado)
- Conexión a Internet

## Pasos para ejecutar el proyecto

1. Copia la carpeta del proyecto a la nueva PC.
2. Abre una terminal dentro de la carpeta `trabajo_final`.
3. Crea el entorno virtual de Python:
   ```bash
   python -m venv .venv
   ```
4. Activa el entorno virtual:
   - En PowerShell:
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - En CMD:
     ```cmd
     .\.venv\Scripts\activate
     ```
5. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
6. Configura la clave de Gemini:
   - En PowerShell:
     ```powershell
     $env:GEMINI_API_KEY="TU_CLAVE_GEMINI"
     ```
   - En CMD:
     ```cmd
     set GEMINI_API_KEY=TU_CLAVE_GEMINI
     ```

## Ejecutar la aplicación

Con el entorno virtual activo, ejecuta:
```bash
python app.py
```

Abre en el navegador:
```text
http://127.0.0.1:5000
```

## Qué hace el proyecto

- Muestra un catálogo de productos.
- Permite buscar y filtrar productos.
- Responde preguntas con Gemini.
- Permite hablar con el micrófono.
- Reproduce la respuesta en voz.

## Si surge un error

- Si falta Flask o Gemini:
  ```bash
  pip install flask google-generativeai
  ```
- Si el servidor no abre, revisa que el entorno virtual esté activado.
- Si el chat no responde, verifica que `GEMINI_API_KEY` esté configurada.
