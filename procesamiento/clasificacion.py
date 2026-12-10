import os
import json
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors
from procesamiento.categorias import CATEGORIAS


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "No se encontró GEMINI_API_KEY en las variables de entorno."
    )

cliente = genai.Client(api_key=api_key)


# Clasificación con IA de las reuniones
def clasificar_reunion(transcripcion):

    if not isinstance(transcripcion, str) or not transcripcion.strip():
        raise ValueError(
            "La transcripción no puede estar vacía."
        )

    prompt = f"""
    Eres un analista comercial especializado en
    soluciones de gestión de contratos.

    Tu tarea es analizar una reunión comercial
    e identificar las características principales
    de la oportunidad de venta.

    Debes utilizar exactamente estas categorías:
    {json.dumps(CATEGORIAS, ensure_ascii=False)}

    CRITERIOS GENERALES:
    - Selecciona una sola opción por dimensión.
    - Utiliza exclusivamente los valores permitidos.
    - Basa tus respuestas en evidencia de la transcripción.
    - No inventes información ni asumas datos no mencionados.
    - Considera el contexto completo de la conversación.
    - Si la evidencia es insuficiente, utiliza la opción
      de no identificado correspondiente, respetando
      exactamente su nombre en las categorías permitidas.

    NECESIDAD Y PROBLEMA:
    - La necesidad principal representa lo que el cliente
      busca conseguir mediante una solución.
    - El problema principal representa la dificultad
      que enfrenta actualmente.
    - Prioriza el aspecto más relevante para el cliente,
      no necesariamente el primero que menciona.

    NIVEL DE INTERÉS:
    - Alto: el cliente expresa intención clara de avanzar,
      solicita una propuesta, piloto o acciones concretas.
    - Medio: muestra interés, pero continúa evaluando
      alternativas o necesita más información.
    - Bajo: expresa poco interés o rechaza avanzar.
    - No confundas interés con cierre de venta.
    - No asumas interés alto únicamente porque
      el cliente hace preguntas.

    OBJECIÓN PRINCIPAL:
    - Identifica la principal preocupación o resistencia
      expresada por el cliente.
    - Diferencia una pregunta informativa de una objeción
      que podría dificultar la contratación.
    - No confundas una restricción presupuestaria con
      una crítica al precio de la solución.
    - Utiliza la opción más cercana entre las categorías
      permitidas, sin inventar nuevas categorías.
    - Si no existe una objeción explícita, utiliza
      la opción correspondiente.

    URGENCIA:
    - Alta: existen plazos cercanos o una necesidad
      explícita de implementar pronto.
    - Media: existe una necesidad temporal, pero
      sin presión inmediata.
    - Baja: no hay apuro o la implementación
      está prevista a largo plazo.
    - No infieras urgencia únicamente por el interés.
    - Respeta las opciones exactas disponibles.

    ROL DEL INTERLOCUTOR:
    - Decisor: tiene autoridad explícita para aprobar
      la contratación o inversión.
    - Influenciador: participa en la evaluación o
      recomendación, pero otra persona o comité
      tiene la aprobación final.
    - No clasifiques automáticamente como decisor
      a quien lidera la reunión o comunica una decisión.
    - No infieras autoridad únicamente por el cargo.
    - Si el rol no está claro, utiliza la opción
      correspondiente de no identificado.

    BARRERA DE AVANCE:
    - Identifica el principal obstáculo que impide
      concretamente el siguiente paso comercial.
    - Diferencia las preocupaciones del cliente
      de los obstáculos reales para avanzar.
    - Si una aprobación, revisión o dificultad
      ya fue resuelta, no la consideres una
      barrera pendiente.
    - Prioriza la situación actual de la oportunidad,
      especialmente en reuniones de seguimiento.
    - Si no existe una barrera pendiente, utiliza
      la opción correspondiente.

    JUSTIFICACIÓN:
    - Explica brevemente por qué seleccionaste
      las categorías.
    - Menciona evidencia concreta de la conversación.
    - No incluyas afirmaciones que no estén respaldadas
      por la transcripción.

    Devuelve exclusivamente un objeto JSON con las
    siete dimensiones y un campo adicional llamado
    "justificacion".

    TRANSCRIPCIÓN:
    {transcripcion}
    """


    max_intentos = 4

    for intento in range(max_intentos):

        try:
            respuesta = cliente.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={
                    "response_mime_type": "application/json"
                }
            )

            break

        except errors.ServerError as error:

            if error.code not in [500, 502, 503, 504]:
                raise

            if intento == max_intentos - 1:
                raise

            espera = 2 ** (intento + 1)
            time.sleep(espera)

    if not respuesta.text:
        raise ValueError(
            "Gemini devolvió una respuesta vacía."
        )

    try:
        resultado = json.loads(respuesta.text)

    except json.JSONDecodeError as error:
        raise ValueError(
            "Gemini devolvió un JSON inválido."
        ) from error

    if not isinstance(resultado, dict):
        raise ValueError(
            "Gemini debe devolver un objeto JSON."
        )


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
