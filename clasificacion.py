
import os
import json
from dotenv import load_dotenv
from google import genai
from categorias import CATEGORIAS

load_dotenv()

cliente = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)



def clasificar_reunion(transcripcion):

    prompt = f"""
    Eres un analista comercial especializado en
    soluciones de gestión de contratos.

    Clasifica la siguiente reunión comercial.

    Debes utilizar exactamente estas categorías:
    {json.dumps(CATEGORIAS, ensure_ascii=False)}

    CRITERIOS:
    - Selecciona una sola opción por dimensión.
    - Usa únicamente evidencia de la transcripción.
    - Interés alto: el cliente expresa intención clara
      de avanzar o solicita acciones concretas.
    - Interés medio: muestra interés, pero todavía
      está evaluando alternativas.
    - Interés bajo: expresa poco interés o rechaza
      avanzar.
    - No confundas interés con cierre de venta.
    - La urgencia debe basarse en plazos o necesidades
      temporales mencionadas.
    - Para barrera_avance, prioriza el obstáculo que
      impide concretamente el siguiente paso.
    - Usa "No identificado/a" cuando no haya evidencia,
      respetando el valor exacto de cada categoría.
    - No inventes información.

    Devuelve un objeto JSON con las siete dimensiones
    y un campo adicional llamado "justificacion",
    que explique brevemente las clasificaciones
    utilizando evidencia de la conversación.

    TRANSCRIPCIÓN:
    {transcripcion}
    """

    respuesta = cliente.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    resultado = json.loads(respuesta.text)

    # Validar categorías
    for campo, valores_permitidos in CATEGORIAS.items():

        if campo not in resultado:
            raise ValueError(
                f"Falta el campo obligatorio: {campo}"
            )

        if resultado[campo] not in valores_permitidos:
            raise ValueError(
                f"Categoría inválida en {campo}: "
                f"{resultado[campo]}"
            )

    if not isinstance(resultado.get("justificacion"), str):
        raise ValueError(
            "Falta una justificación válida."
        )

    return resultado

