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

        /* Contenedor de indicadores comerciales */
        div[data-testid="stVerticalBlock"][class*="st-key-indicadores_comerciales"] {
            background-color: #E8F2F8 !important;
            border: 1px solid #B5D0E0 !important;
            border-radius: 12px !important;
            padding: 20px !important;
        }

        /* Tarjetas de hallazgos comerciales */
        div[data-testid="stVerticalBlock"][class*="st-key-hallazgo_"] {
            background-color: #D5E7F2 !important;
            border: 1px solid #9DBFD4 !important;
            border-radius: 12px !important;
        }

        /* Tarjetas del explorador de clientes */
        div[data-testid="stVerticalBlock"][class*="st-key-explorador_"] {
            background-color: #E8F2F8 !important;
            border: 1px solid #B5D0E0 !important;
            border-radius: 12px !important;
        }

        /* Tarjetas de resultados de clasificación con IA */
        div[data-testid="stVerticalBlock"][class*="st-key-resultado_ia_"] {
            background-color: #E8F2F8 !important;
            border: 1px solid #B5D0E0 !important;
            border-radius: 12px !important;
        }

        /* Altura mínima de indicadores */
        div[data-testid="stMetric"] {
            min-height: 105px;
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
