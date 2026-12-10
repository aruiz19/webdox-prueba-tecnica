import time
from pathlib import Path
import pandas as pd
from procesamiento.limpieza_datos import limpiar_datos
from procesamiento.clasificacion import clasificar_reunion
from procesamiento.categorias import CATEGORIAS


CARPETA = Path(__file__).resolve().parent.parent / "data_reuniones"

RUTA_ORIGINAL = CARPETA / "prueba_tecnica_csv.csv"

RUTA_RESULTADOS = CARPETA / "reuniones_clasificadas_v2.csv"

COLUMNA_TRANSCRIPCION = "Transcripción de la reunión de ventas"


# Procesa las reuniones, guarda las clasificaciones y permite recuperar el progreso
def main():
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
            encoding="utf-8-sig",
            dtype={"Número de teléfono": "string"}
        )

        if len(anteriores) != len(df):
            raise ValueError(
                "El archivo original cambió de tamaño. "
                "Revisa los datos antes de continuar."
            )

        if not anteriores["Nombre del cliente"].fillna("").equals(
            df["Nombre del cliente"].fillna("")
        ):
            raise ValueError(
                "El orden de las reuniones cambió. "
                "No es seguro recuperar las clasificaciones."
            )

        for columna in [*CATEGORIAS, "justificacion"]:

            if columna in anteriores.columns:
                df[columna] = anteriores[columna]


    for indice, fila in df.iterrows():

        if pd.notna(df.at[indice, "justificacion"]):
            continue

        transcripcion = fila[COLUMNA_TRANSCRIPCION]

        if pd.isna(transcripcion) or not str(transcripcion).strip():

            print(
                f"Reunión {indice + 1}: sin transcripción."
            )

            continue

        print(
            f"Analizando reunión {indice + 1}/{len(df)}: "
            f"{fila['Nombre del cliente']}"
        )

        try:

            resultado = clasificar_reunion(
                str(transcripcion)
            )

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

            print(
                f"Error en reunión {indice + 1}: {error}"
            )

            df.to_csv(
                RUTA_RESULTADOS,
                index=False,
                encoding="utf-8-sig"
            )

            print(
                "Proceso detenido. "
                "Puedes retomarlo después."
            )

            break


    total = len(df)

    clasificadas = df["justificacion"].notna().sum()

    sin_transcripcion = (
        df[COLUMNA_TRANSCRIPCION].isna()
        | df[COLUMNA_TRANSCRIPCION].astype(
            "string"
        ).str.strip().eq("").fillna(False)
    ).sum()

    print("\nProceso finalizado.")

    print(f"Total de reuniones: {total}")
    print(f"Clasificadas: {clasificadas}")
    print(f"Sin transcripción: {sin_transcripcion}")

    print(
        f"Pendientes con transcripción: "
        f"{total - clasificadas - sin_transcripcion}"
    )

    print(f"Resultados guardados en: {RUTA_RESULTADOS}")


if __name__ == "__main__":
    main()
