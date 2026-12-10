import streamlit as st


COLORES = {
    "azul": "#739FBD",
    "verde": "#A8C5BA",
    "coral": "#E2B49D",
    "lavanda": "#B7A7CD",
    "gris": "#A9B9C7",
    "azul_claro": "#C7DCE8",
    "texto": "#263746",
    "fondo": "#F7F9FB"
}

PALETA = [
    COLORES["azul"],
    COLORES["verde"],
    COLORES["coral"],
    COLORES["lavanda"],
    COLORES["gris"],
    COLORES["azul_claro"]
]

COLORES_OBJECIONES = {
    "Precio": COLORES["coral"],
    "Seguridad": COLORES["azul"],
    "Integración": COLORES["lavanda"],
    "Ninguna": COLORES["verde"],
    "Otra": COLORES["gris"],
    "No identificada": COLORES["gris"]
}


# Estilos generales de Streamlit
def aplicar_estilos():

    st.markdown(
        """
        <style>

        /* Espaciado general */
        .block-container {
            padding-top: 2rem !important;
        }

        /* Barra lateral de navegación */
        section[data-testid="stSidebar"] {
            background-color: #DCE8F0 !important;
            border-right: 1px solid #B5CBD9;
        }

        /* Títulos de secciones */
        h2, h3, h4 {
            color: #527F9E;
        }

        /* Filtros desplegables */
        div[data-baseweb="select"] > div {
            border: 1px solid #A9C9DC;
            border-radius: 10px;
        }

        div[data-baseweb="select"]:focus-within > div {
            border-color: #739FBD;
        }

        /* Contenedor del resumen comercial */
        .st-key-indicadores_comerciales {
            background-color: #F7F9FB !important;
            border: 1.5px solid #8DAAB8 !important;
            border-radius: 12px !important;
            padding: 22px !important;
        }

        /* Tres columnas del mismo ancho */
        .st-key-indicadores_comerciales
        [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
            gap: 0 !important;
        }

        /* Cada indicador ocupa un tercio del espacio */
        .st-key-indicadores_comerciales
        [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"])
        > [data-testid="stColumn"] {
            flex: 1 1 0 !important;
            width: 0 !important;
            min-width: 0 !important;
            box-sizing: border-box !important;
        }

        /* Separadores verticales */
        .st-key-indicadores_comerciales
        [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"])
        > [data-testid="stColumn"]:not(:last-child) {
            border-right: 1.5px solid #8DAAB8 !important;
        }

        /* Indicadores sin tarjetas individuales */
        .st-key-indicadores_comerciales [data-testid="stMetric"] {
            display: flex !important;
            flex-direction: column !important;
            align-items: center !important;
            text-align: center !important;
            background: transparent !important;
            border: none !important;
            border-radius: 0 !important;
            padding: 10px 12px !important;
            min-height: 100px;
        }

        /* Centra los títulos y valores */
        .st-key-indicadores_comerciales
        [data-testid="stMetricLabel"],
        .st-key-indicadores_comerciales
        [data-testid="stMetricValue"] {
            width: 100%;
            text-align: center !important;
            justify-content: center !important;
        }

        .st-key-indicadores_comerciales
        [data-testid="stMetric"] > div {
            width: 100%;
            text-align: center !important;
        }

        /* Hallazgo: necesidades más frecuentes */
        .st-key-hallazgo_necesidad {
            background-color: #DCECF6 !important;
            border: 1px solid #A9C9DC !important;
            border-radius: 12px !important;
        }

        /* Hallazgo: objeción con menor cierre */
        .st-key-hallazgo_objecion {
            background-color: #F8EAE3 !important;
            border: 1px solid #E2B49D !important;
            border-radius: 12px !important;
        }

        /* Hallazgo: barrera en ventas no cerradas */
        .st-key-hallazgo_barrera {
            background-color: #E5F1EB !important;
            border: 1px solid #A8C5BA !important;
            border-radius: 12px !important;
        }

        /* Tarjetas del explorador de clientes */
        div[data-testid="stVerticalBlock"][class*="st-key-explorador_"] {
            background-color: #E7EFF2 !important;
            border: 1px solid #B5CBD5 !important;
            border-top: 3px solid #628FA3 !important;
            border-radius: 12px !important;
        }

        /* Tarjetas de resultados de clasificación con IA */
        div[data-testid="stVerticalBlock"][class*="st-key-resultado_ia_"] {
            background-color: #E7EFF2 !important;
            border: 1px solid #B5CBD5 !important;
            border-top: 3px solid #628FA3 !important;
            border-radius: 12px !important;
        }

        /* Centrar títulos de los indicadores */
        .st-key-indicadores_comerciales [data-testid="stMetricLabel"] {
            width: 100% !important;
            display: flex !important;
            justify-content: center !important;
        }

        .st-key-indicadores_comerciales [data-testid="stMetricLabel"] p {
            text-align: center !important;
            width: 100% !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


# Configuración visual de gráficos Plotly
def estilizar_grafico(fig, altura=380):

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color=COLORES["texto"],
            size=12
        ),
        margin=dict(
            l=20,
            r=80,
            t=30,
            b=45
        ),
        height=altura,
        showlegend=False
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=False,
        zeroline=False
    )

    return fig
