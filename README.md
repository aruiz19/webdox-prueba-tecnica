# webdox-prueba-tecnica


Permite clasificar transcripciones de reuniones comerciales utilizando Google Gemini y analizar los resultados mediante un dashboard interactivo en Streamlit.

## 1. Ejecución local

**1. Clonar el repositorio**

```bash
git clone https://github.com/aruiz19/webdox-prueba-tecnica.git
cd webdox-prueba-tecnica
```

**2. Crear y activar un entorno virtual**

```bash
python -m venv .venv
```

En Windows (Git Bash):

```bash
source .venv/Scripts/activate
```

**3. Instalar las dependencias**

```bash
pip install -r requirements.txt
```

**4. Configurar la API de Gemini**

Crear un archivo `.env` en la raíz del proyecto con el siguiente contenido:

```env
GEMINI_API_KEY=TU_CLAVE_API
```

**5. Ejecutar la aplicación**

```bash
streamlit run app.py
```

La aplicación estará disponible en `http://localhost:8501`.

## 2. Arquitectura

El proyecto está organizado en las siguientes carpetas:

- **`procesamiento/`:** limpieza de datos, definición de categorías y clasificación de reuniones con Gemini.
- **`vistas/`:** dashboard comercial y explorador de clientes.
- **`interfaz/`:** estilos y componentes visuales reutilizables.
- **`data_reuniones/`:** datos originales y resultados de clasificación.

El archivo `app.py` contiene la estructura principal de la aplicación y conecta sus distintas secciones.

## 3. Principales decisiones técnicas

- **Categorías:** definí siete categorías comerciales, cada una con opciones de respuesta específicas para organizar la información.
- **Clasificación con IA:** utilicé un prompt estructurado para que Gemini identificara información basada en las transcripciones. Las respuestas se generan en formato JSON y se validan.
- **Almacenamiento de resultados:** decidí guardar las clasificaciones en un CSV para evitar llamadas innecesarias a Gemini. El procesamiento también permite guardar el avance y retomar reuniones pendientes.
- **Análisis:** incluí indicadores y visualizaciones para analizar las características de las reuniones e identificar tendencias.
