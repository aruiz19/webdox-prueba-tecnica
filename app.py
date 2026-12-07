import streamlit as st
import pandas as pd
from pathlib import Path

from limpieza_datos import limpiar_datos
from clasificacion import clasificar_reunion
from dashboard import mostrar_dashboard
from explorador_clientes import mostrar_explorador


st.set_page_config(
    page_title="Webdox - Análisis Comercial",
    layout="wide"
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("Análisis de reuniones comerciales")

st.caption(
    "Análisis de reuniones de ventas mediante inteligencia artificial."
)


CARPETA = Path(__file__).parent / "data_reuniones"

RUTA_ORIGINAL = CARPETA / "prueba_tecnica_csv.csv"
RUTA_RESULTADOS = CARPETA / "reuniones_clasificadas.csv"


df = pd.read_csv(
    RUTA_ORIGINAL,
    sep=";",
    encoding="utf-8-sig",
    dtype={"Número de teléfono": "string"}
)

df = limpiar_datos(df)

if RUTA_RESULTADOS.exists():

    df_clasificado = pd.read_csv(
        RUTA_RESULTADOS,
        encoding="utf-8-sig",
        dtype={"Número de teléfono": "string"}
    )

else:
    df_clasificado = None


seccion = st.sidebar.radio(
    "Navegación",
    [
        "Dashboard comercial",
        "Explorador de clientes",
        "Clasificación con IA"
    ]
)


if seccion == "Dashboard comercial":

    if df_clasificado is not None:
        mostrar_dashboard(df_clasificado)

    else:
        st.info(
            "Todavía no hay reuniones clasificadas."
        )


elif seccion == "Explorador de clientes":

    if df_clasificado is not None:
        mostrar_explorador(df_clasificado)

    else:
        st.info(
            "Todavía no hay reuniones clasificadas."
        )


elif seccion == "Clasificación con IA":

    st.header("Clasificación de reuniones con IA")

    st.write(
        "Selecciona una reunión para analizar su "
        "transcripción e identificar información comercial."
    )

    indice = st.selectbox(
        "Selecciona una reunión",
        options=range(len(df)),
        format_func=lambda i: (
            f"{i + 1} - "
            f"{df.iloc[i]['Nombre del cliente']}"
        )
    )

    reunion = df.iloc[indice]

    st.write(
        "**Ejecutivo comercial:**",
        reunion["Vendedor Asignado"]
    )

    transcripcion = reunion[
        "Transcripción de la reunión de ventas"
    ]

    with st.expander("Ver transcripción"):
        if pd.notna(transcripcion):
            st.write(transcripcion)
        else:
            st.info(
                "Esta reunión no tiene transcripción."
            )

    if st.button("Analizar reunión", type="primary"):

        if pd.notna(transcripcion) and str(transcripcion).strip():

            with st.spinner("Analizando reunión..."):

                try:
                    resultado = clasificar_reunion(
                        str(transcripcion)
                    )

                    st.success(
                        "Clasificación completada."
                    )

                    st.json(resultado)

                except Exception as error:
                    st.error(
                        f"No se pudo analizar la reunión: {error}"
                    )

        else:
            st.warning(
                "Esta reunión no tiene transcripción."
            )
