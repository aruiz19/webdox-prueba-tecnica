import streamlit as st
import pandas as pd
from pathlib import Path
from procesamiento.limpieza_datos import limpiar_datos
from procesamiento.clasificacion import clasificar_reunion
from vistas.dashboard import mostrar_dashboard
from vistas.explorador_clientes import mostrar_explorador
from interfaz.estilos import aplicar_estilos
from interfaz.componentes import mostrar_tarjetas_clasificacion


# Configura la página y aplica los estilos de la aplicación
st.set_page_config(
    page_title="Análisis Comercial",
    layout="wide"
)

aplicar_estilos()


st.title("Análisis de reuniones comerciales")

st.caption(
    "Análisis de reuniones de ventas mediante inteligencia artificial."
)

# Carga los datos originales y las clasificaciones guardadas
CARPETA = Path(__file__).resolve().parent / "data_reuniones"

RUTA_ORIGINAL = CARPETA / "prueba_tecnica_csv.csv"
RUTA_RESULTADOS = CARPETA / "reuniones_clasificadas_v2.csv"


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


# Permite seleccionar las distintas secciones de la aplicación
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
        "Analiza una transcripción comercial para identificar "
        "necesidades, problemas, interés y posibles barreras "
        "para avanzar en el proceso de venta."
    )

    # Permite seleccionar una reunión existente o ingresar una nueva transcripción
    origen = st.radio(
        "Origen de la transcripción",
        [
            "Reunión existente",
            "Nueva transcripción"
        ],
        horizontal=True
    )

    transcripcion = ""
    identificador = ""


    if origen == "Reunión existente":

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

        valor = reunion[
            "Transcripción de la reunión de ventas"
        ]

        if pd.notna(valor):

            transcripcion = str(valor)

        identificador = f"reunion_{indice}"

        with st.expander("Ver transcripción"):

            if transcripcion.strip():

                st.write(transcripcion)

            else:

                st.info(
                    "Esta reunión no tiene transcripción."
                )


    else:

        transcripcion = st.text_area(
            "Ingresa la transcripción",
            placeholder=(
                "Pega aquí el texto de una reunión comercial..."
            ),
            height=250
        )

        identificador = "nueva_transcripcion"



    if "resultado_ia" not in st.session_state:

        st.session_state.resultado_ia = None

    if "texto_analizado" not in st.session_state:

        st.session_state.texto_analizado = None

    if "identificador_analizado" not in st.session_state:

        st.session_state.identificador_analizado = None


    if st.button(
        "Analizar reunión",
        type="primary"
    ):

        if not transcripcion.strip():

            st.warning(
                "Ingresa o selecciona una transcripción válida."
            )

        else:

            with st.spinner(
                "Analizando reunión con Gemini..."
            ):

                try:

                    resultado = clasificar_reunion(
                        transcripcion
                    )

                    st.session_state.resultado_ia = resultado

                    st.session_state.texto_analizado = (
                        transcripcion
                    )

                    st.session_state.identificador_analizado = (
                        identificador
                    )

                except Exception as error:

                    st.session_state.resultado_ia = None
                    st.session_state.texto_analizado = None
                    st.session_state.identificador_analizado = None

                    st.error(
                        "No fue posible clasificar la reunión. "
                        "Inténtalo nuevamente."
                    )

                    print(f"Error al clasificar reunión: {error}")


    # Muestra los resultados de la última transcripción analizada
    resultado = st.session_state.resultado_ia

    if (
        resultado is not None
        and st.session_state.texto_analizado == transcripcion
        and st.session_state.identificador_analizado == identificador
    ):

        st.divider()

        st.success(
            "Clasificación completada correctamente."
        )

        st.subheader("Resultados del análisis")

        mostrar_tarjetas_clasificacion(
            resultado,
            prefijo="resultado_ia"
        )


        st.markdown(
            "#### Justificación del análisis"
        )

        with st.container(border=True):

            st.write(
                resultado.get(
                    "justificacion",
                    "Sin justificación disponible."
                )
            )
