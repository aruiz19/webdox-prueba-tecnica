import json
import time
from pathlib import Path
import pandas as pd
from limpieza_datos import limpiar_datos
from clasificacion import clasificar_reunion
from categorias import CATEGORIAS

CARPETA = Path(__file__).parent / "data_reuniones"
RUTA_ORIGINAL = CARPETA / "prueba_tecnica_csv.csv"
RUTA_RESULTADOS = CARPETA / "reuniones_clasificadas.csv"

COLUMNA_TRANSCRIPCION = "Transcripción de la reunión de ventas"

df = pd.read_csv(
    RUTA_ORIGINAL,
    sep=";",
    encoding="utf-8-sig",
    dtype={"Número de teléfono": "string"}
)

df = limpiar_datos(df)

for columna in CATEGORIAS:
    df[columna] = None

df["justificacion"] = None

if RUTA_RESULTADOS.exists():
    anteriores = pd.read_csv(
        RUTA_RESULTADOS,
        encoding="utf-8-sig"
    )

    if len(anteriores) != len(df):
        raise ValueError(
            "El archivo original cambió de tamaño. "
            "Revisa los datos antes de continuar."
        )

    for columna in [*CATEGORIAS, "justificacion"]:
        if columna in anteriores.columns:
            df[columna] = anteriores[columna]

def clasificar_con_reintentos(transcripcion, max_intentos=5):
    for intento in range(max_intentos):
        try:
            return clasificar_reunion(transcripcion)

        except Exception as error:
            mensaje = str(error)

            if "503" not in mensaje and "UNAVAILABLE" not in mensaje:
                raise

            if intento == max_intentos - 1:
                raise

            espera = 15 * (2 ** intento)

            print(
                f"Gemini no disponible. "
                f"Reintentando en {espera} segundos..."
            )

            time.sleep(espera)

for indice, fila in df.iterrows():

    if pd.notna(df.at[indice, "justificacion"]):
        continue

    transcripcion = fila[COLUMNA_TRANSCRIPCION]

    if pd.isna(transcripcion) or not str(transcripcion).strip():
        print(f"Reunión {indice + 1}: sin transcripción.")
        continue

    print(
        f"Analizando reunión {indice + 1}/{len(df)}: "
        f"{fila['Nombre del cliente']}"
    )

    try:
        resultado = clasificar_con_reintentos(str(transcripcion))

        for columna in CATEGORIAS:
            df.at[indice, columna] = resultado[columna]

        df.at[indice, "justificacion"] = (
            resultado["justificacion"]
        )

        df.to_csv(
            RUTA_RESULTADOS,
            index=False,
            encoding="utf-8-sig"
        )

        print("Clasificación guardada.")

        time.sleep(10)

    except Exception as error:
        print(f"Error en reunión {indice + 1}: {error}")

        df.to_csv(
            RUTA_RESULTADOS,
            index=False,
            encoding="utf-8-sig"
        )

        print("Proceso detenido. Puedes retomarlo después.")
        break

print("Proceso finalizado.")
