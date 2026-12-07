import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from limpieza_datos import limpiar_datos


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


def aplicar_estilos():

    st.markdown(
        """
        <style>

        /* Contenedor de indicadores comerciales */
        div[data-testid="stVerticalBlock"][class*="st-key-indicadores_comerciales"] {
            background-color: #E8F2F8 !important;
            border: 1px solid #B5D0E0 !important;
            border-radius: 12px !important;
            padding: 20px !important;
        }

        /* Tarjetas de hallazgos */
        div[data-testid="stVerticalBlock"][class*="st-key-hallazgo_"] {
            background-color: #D5E7F2 !important;
            border: 1px solid #9DBFD4 !important;
            border-radius: 12px !important;
        }

        /* Altura de los indicadores */
        div[data-testid="stMetric"] {
            min-height: 105px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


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


def calcular_tasas(datos, columna):

    datos_validos = datos[
        datos["Cierre"].isin([0, 1])
        & datos[columna].notna()
    ].copy()

    if datos_validos.empty:
        return pd.DataFrame()

    resumen = (
        datos_validos
        .groupby(columna)
        .agg(
            reuniones=("Cierre", "size"),
            cierres=("Cierre", "sum")
        )
        .reset_index()
    )

    resumen["tasa_cierre"] = (
        resumen["cierres"]
        / resumen["reuniones"]
        * 100
    )

    resumen["etiqueta"] = (
        resumen["tasa_cierre"]
        .map(lambda x: f"{x:.1f}%")
        + " ("
        + resumen["cierres"].astype(int).astype(str)
        + "/"
        + resumen["reuniones"].astype(int).astype(str)
        + ")"
    )

    return resumen.sort_values(
        "tasa_cierre",
        ascending=True
    )



def mostrar_hallazgos(datos):

    st.markdown("#### Hallazgos comerciales")

    col1, col2, col3 = st.columns(
        3,
        gap="medium"
    )


    necesidades = (
        datos["necesidad_principal"]
        .dropna()
    )

    necesidades = necesidades[
        ~necesidades.isin(
            ["No identificada", "Otra"]
        )
    ]

    with col1:

        with st.container(
            border=True,
            height=290,
            key="hallazgo_necesidad"
        ):

            st.markdown(
                "**Necesidad más frecuente**"
            )

            if necesidades.empty:

                st.info("Sin datos suficientes.")

            else:

                conteos = necesidades.value_counts()

                categoria = conteos.index[0]
                cantidad = int(conteos.iloc[0])

                porcentaje = (
                    cantidad / len(datos) * 100
                )

                st.metric(
                    categoria,
                    f"{porcentaje:.1f}%"
                )

                st.caption(
                    f"Identificada en {cantidad} de "
                    f"{len(datos)} reuniones."
                )


    tasas = calcular_tasas(
        datos,
        "objecion_principal"
    )

    with col2:

        with st.container(
            border=True,
            height=290,
            key="hallazgo_objecion"
        ):

            st.markdown(
                "**Objeción con menor cierre**"
            )

            if not tasas.empty:

                tasas = tasas[
                    (tasas["reuniones"] >= 5)
                    & (
                        ~tasas["objecion_principal"]
                        .isin([
                            "Ninguna",
                            "No identificada",
                            "Otra"
                        ])
                    )
                ]

            if tasas.empty:

                st.info(
                    "No hay categorías con al menos "
                    "5 reuniones y resultado conocido."
                )

            else:

                peor = tasas.loc[
                    tasas["tasa_cierre"].idxmin()
                ]

                st.metric(
                    peor["objecion_principal"],
                    f"{peor['tasa_cierre']:.1f}%"
                )

                st.caption(
                    f"{int(peor['cierres'])} ventas cerradas "
                    f"de {int(peor['reuniones'])} reuniones."
                )


    no_cerradas = datos[
        datos["Cierre"] == 0
    ]

    barreras = (
        no_cerradas["barrera_avance"]
        .dropna()
    )

    barreras = barreras[
        ~barreras.isin([
            "Ninguna",
            "No identificada",
            "Otra"
        ])
    ]

    with col3:

        with st.container(
            border=True,
            height=290,
            key="hallazgo_barrera"
        ):

            st.markdown(
                "**Barrera en ventas no cerradas**"
            )

            if barreras.empty:

                st.info("Sin datos suficientes.")

            else:

                conteos = barreras.value_counts()

                categoria = conteos.index[0]
                cantidad = int(conteos.iloc[0])

                st.metric(
                    categoria,
                    f"{cantidad} reuniones"
                )

                st.caption(
                    "Barrera más frecuente entre "
                    "las oportunidades no cerradas."
                )

    st.caption(
        "Hallazgos calculados sobre las reuniones filtradas. "
        "Las tasas de cierre consideran únicamente resultados "
        "válidos. Para identificar la objeción con menor cierre "
        "se exige un mínimo de 5 reuniones por categoría."
    )


def mostrar_dashboard(df):

    aplicar_estilos()

    df = limpiar_datos(df.copy())

    st.subheader("Resumen comercial")

    datos = df[
        df["justificacion"].notna()
    ].copy()

    if datos.empty:

        st.warning(
            "Todavía no hay reuniones clasificadas."
        )
        return

    datos["Cierre"] = pd.to_numeric(
        datos["Cierre"],
        errors="coerce"
    )


    st.markdown("#### Filtros")

    with st.container(
        key="filtros_comerciales"
    ):

        filtro1, filtro2, filtro3 = st.columns(
            3,
            gap="large"
        )

        with filtro1:

            ejecutivos = sorted(
                datos["Vendedor Asignado"]
                .dropna()
                .unique()
                .tolist()
            )

            ejecutivo = st.selectbox(
                "Ejecutivo comercial",
                ["Todos"] + ejecutivos
            )

        with filtro2:

            necesidades = sorted(
                datos["necesidad_principal"]
                .dropna()
                .unique()
                .tolist()
            )

            necesidad = st.selectbox(
                "Necesidad principal",
                ["Todas"] + necesidades
            )

        with filtro3:

            resultado = st.selectbox(
                "Resultado de venta",
                [
                    "Todos",
                    "Cerrada",
                    "No cerrada",
                    "Sin información"
                ]
            )


    if ejecutivo != "Todos":

        datos = datos[
            datos["Vendedor Asignado"] == ejecutivo
        ]

    if necesidad != "Todas":

        datos = datos[
            datos["necesidad_principal"] == necesidad
        ]

    if resultado == "Cerrada":

        datos = datos[
            datos["Cierre"] == 1
        ]

    elif resultado == "No cerrada":

        datos = datos[
            datos["Cierre"] == 0
        ]

    elif resultado == "Sin información":

        datos = datos[
            datos["Cierre"].isna()
        ]

    st.caption(
        f"Mostrando {len(datos)} reuniones "
        f"de {len(df)} registros totales."
    )

    if datos.empty:

        st.info(
            "No hay reuniones que coincidan "
            "con los filtros seleccionados."
        )
        return

    st.divider()


    total = len(datos)

    cierres_validos = datos[
        datos["Cierre"].isin([0, 1])
    ]["Cierre"]

    tasa_cierre = (
        (cierres_validos == 1).mean() * 100
        if not cierres_validos.empty
        else None
    )

    interes_alto = (
        (datos["nivel_interes"] == "Alto").mean()
        * 100
    )

    
    with st.container(key="indicadores_comerciales"):

        col1, col2, col3 = st.columns(
            3,
            gap="large"
        )

        with col1:
            st.metric(
                "Reuniones clasificadas",
                total
            )

        with col2:
            st.metric(
                "Tasa de cierre",
                f"{tasa_cierre:.1f}%"
                if tasa_cierre is not None
                else "N/D"
            )

        with col3:
            st.metric(
                "Interés alto",
                f"{interes_alto:.1f}%"
            )

        st.caption(
            "La tasa de cierre considera únicamente "
            f"las {len(cierres_validos)} reuniones "
            "con resultado de venta válido."
        )


    st.divider()


    mostrar_hallazgos(datos)

    st.divider()


    col_izquierda, col_derecha = st.columns(
        2,
        gap="large"
    )


    with col_izquierda:

        st.markdown(
            "#### Necesidades principales"
        )

        necesidades_df = (
            datos["necesidad_principal"]
            .value_counts()
            .reset_index()
        )

        necesidades_df.columns = [
            "Necesidad",
            "Reuniones"
        ]

        necesidades_df = (
            necesidades_df.sort_values(
                "Reuniones",
                ascending=True
            )
        )

        fig_necesidades = px.bar(
            necesidades_df,
            x="Reuniones",
            y="Necesidad",
            orientation="h",
            text="Reuniones",
            color_discrete_sequence=[
                COLORES["azul"]
            ]
        )

        fig_necesidades.update_traces(
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0
        )

        fig_necesidades = estilizar_grafico(
            fig_necesidades,
            altura=380
        )

        fig_necesidades.update_layout(
            xaxis_title=None,
            yaxis_title=None,
            xaxis_range=[
                0,
                max(
                    necesidades_df["Reuniones"].max()
                    * 1.2,
                    1
                )
            ]
        )

        st.plotly_chart(
            fig_necesidades,
            use_container_width=True
        )


    with col_derecha:

        st.markdown(
            "#### Objeciones comerciales"
        )

        objeciones = (
            datos["objecion_principal"]
            .value_counts()
            .reset_index()
        )

        objeciones.columns = [
            "Objeción",
            "Reuniones"
        ]

        fig_objeciones = px.pie(
            objeciones,
            names="Objeción",
            values="Reuniones",
            hole=0.58,
            color_discrete_sequence=PALETA
        )

        fig_objeciones.update_traces(
            textposition="inside",
            texttemplate="%{percent:.1%}",
            hovertemplate=(
                "%{label}<br>"
                "Reuniones: %{value}<br>"
                "Porcentaje: %{percent:.1%}"
                "<extra></extra>"
            ),
            marker=dict(
                line=dict(
                    color=COLORES["fondo"],
                    width=2
                )
            )
        )

        fig_objeciones = estilizar_grafico(
            fig_objeciones,
            altura=380
        )

        fig_objeciones.update_layout(
            showlegend=True,
            legend=dict(
                orientation="v",
                x=1,
                y=0.5,
                font=dict(size=11)
            ),
            margin=dict(
                l=10,
                r=10,
                t=20,
                b=20
            ),
            annotations=[
                dict(
                    text=(
                        f"<b>{int(objeciones['Reuniones'].sum())}</b>"
                        "<br>reuniones"
                    ),
                    x=0.5,
                    y=0.5,
                    font=dict(
                        size=17,
                        color=COLORES["texto"]
                    ),
                    showarrow=False
                )
            ]
        )

        st.plotly_chart(
            fig_objeciones,
            use_container_width=True
        )

    st.divider()


    st.markdown(
        "#### Tasa de cierre por necesidad"
    )

    tasa_necesidad = calcular_tasas(
        datos,
        "necesidad_principal"
    )

    if tasa_necesidad.empty:

        st.info(
            "No hay resultados de venta "
            "disponibles para este análisis."
        )

    else:

        fig_necesidad = go.Figure()

        fig_necesidad.add_trace(
            go.Scatter(
                x=tasa_necesidad["tasa_cierre"],
                y=tasa_necesidad["necesidad_principal"],
                mode="markers+text",
                text=tasa_necesidad["etiqueta"],
                textposition="middle right",
                cliponaxis=False,
                textfont=dict(
                    size=13,
                    color=COLORES["texto"]
                ),
                marker=dict(
                    size=15,
                    color=COLORES["verde"],
                    line=dict(
                        color=COLORES["texto"],
                        width=0.5
                    )
                ),
                customdata=tasa_necesidad[
                    ["reuniones", "cierres"]
                ].to_numpy(),
                hovertemplate=(
                    "%{y}<br>"
                    "Tasa de cierre: %{x:.1f}%<br>"
                    "Reuniones: %{customdata[0]}<br>"
                    "Ventas cerradas: %{customdata[1]}"
                    "<extra></extra>"
                )
            )
        )

        fig_necesidad = estilizar_grafico(
            fig_necesidad,
            altura=420
        )

        fig_necesidad.update_layout(
            xaxis=dict(
                title="Tasa de cierre (%)",
                range=[-5, 125],
                tickvals=[0, 25, 50, 75, 100],
                ticksuffix="%",
                showgrid=True,
                gridcolor="rgba(115,159,189,0.10)",
                zeroline=False
            ),
            yaxis=dict(
                title=None,
                automargin=False
            ),
            margin=dict(
                l=160,
                r=100,
                t=30,
                b=50
            )
        )

        _, columna_central, _ = st.columns(
            [1, 6, 1]
        )

        with columna_central:

            st.plotly_chart(
                fig_necesidad,
                use_container_width=True
            )

    st.divider()


    st.markdown(
        "#### Tasa de cierre por objeción"
    )

    tasa_objecion = calcular_tasas(
        datos,
        "objecion_principal"
    )

    if tasa_objecion.empty:

        st.info(
            "No hay resultados de venta "
            "disponibles para este análisis."
        )

    else:

        colores_objeciones = {
            "Precio": COLORES["coral"],
            "Seguridad": COLORES["azul"],
            "Integración": COLORES["lavanda"],
            "Ninguna": COLORES["verde"],
            "Otra": COLORES["gris"],
            "No identificada": COLORES["gris"]
        }

        colores_barras = [
            colores_objeciones.get(
                objecion,
                COLORES["azul_claro"]
            )
            for objecion in tasa_objecion[
                "objecion_principal"
            ]
        ]

        fig_objeciones_cierre = go.Figure()

        fig_objeciones_cierre.add_trace(
            go.Bar(
                x=tasa_objecion["tasa_cierre"],
                y=tasa_objecion["objecion_principal"],
                orientation="h",
                text=tasa_objecion["etiqueta"],
                textposition="outside",
                cliponaxis=False,
                marker_color=colores_barras,
                customdata=tasa_objecion[
                    ["reuniones", "cierres"]
                ].to_numpy(),
                hovertemplate=(
                    "%{y}<br>"
                    "Tasa de cierre: %{x:.1f}%<br>"
                    "Reuniones: %{customdata[0]}<br>"
                    "Ventas cerradas: %{customdata[1]}"
                    "<extra></extra>"
                )
            )
        )

        fig_objeciones_cierre = estilizar_grafico(
            fig_objeciones_cierre,
            altura=420
        )

        fig_objeciones_cierre.update_layout(
            xaxis=dict(
                title="Tasa de cierre (%)",
                range=[-5, 125],
                tickvals=[0, 25, 50, 75, 100],
                ticksuffix="%",
                showgrid=True,
                gridcolor="rgba(115,159,189,0.10)",
                zeroline=False
            ),
            yaxis=dict(
                title=None,
                automargin=False
            ),
            margin=dict(
                l=160,
                r=100,
                t=30,
                b=50
            )
        )

        _, columna_central, _ = st.columns(
            [1, 6, 1]
        )

        with columna_central:

            st.plotly_chart(
                fig_objeciones_cierre,
                use_container_width=True
            )

    st.caption(
        "Las tasas de cierre se calculan utilizando "
        "únicamente reuniones con resultados válidos. "
        "Las cifras entre paréntesis indican ventas "
        "cerradas sobre reuniones con resultado conocido. "
        "Las asociaciones observadas no implican causalidad."
    )

    st.divider()


    st.markdown(
        "#### Barreras de avance y resultados de venta"
    )

    datos_barreras = datos[
        datos["Cierre"].isin([0, 1])
        & datos["barrera_avance"].notna()
    ].copy()

    if datos_barreras.empty:

        st.info(
            "No hay resultados suficientes para "
            "analizar las barreras de avance."
        )

    else:

        datos_barreras["Resultado"] = (
            datos_barreras["Cierre"].map({
                1: "Cerrada",
                0: "No cerrada"
            })
        )

        resumen_barreras = (
            datos_barreras
            .groupby([
                "barrera_avance",
                "Resultado"
            ])
            .size()
            .reset_index(name="Reuniones")
        )

        totales = (
            resumen_barreras
            .groupby("barrera_avance")["Reuniones"]
            .sum()
            .sort_values(ascending=True)
        )

        fig_barreras = px.bar(
            resumen_barreras,
            x="Reuniones",
            y="barrera_avance",
            color="Resultado",
            orientation="h",
            barmode="stack",
            text="Reuniones",
            category_orders={
                "barrera_avance": totales.index.tolist(),
                "Resultado": [
                    "Cerrada",
                    "No cerrada"
                ]
            },
            color_discrete_map={
                "Cerrada": COLORES["verde"],
                "No cerrada": COLORES["coral"]
            },
            labels={
                "barrera_avance": "Barrera de avance"
            }
        )

        fig_barreras.update_traces(
            textposition="inside",
            texttemplate="%{text}",
            hovertemplate=(
                "%{y}<br>"
                "Reuniones: %{x}"
                "<extra>%{fullData.name}</extra>"
            )
        )

        fig_barreras = estilizar_grafico(
            fig_barreras,
            altura=420
        )

        fig_barreras.update_layout(
            showlegend=True,
            legend=dict(
                orientation="h",
                y=1.12,
                x=0.5,
                xanchor="center",
                title=None
            ),
            xaxis_title="Número de reuniones",
            yaxis_title=None,
            margin=dict(
                l=30,
                r=50,
                t=65,
                b=50
            )
        )

        st.plotly_chart(
            fig_barreras,
            use_container_width=True
        )

        st.caption(
            "Distribución de reuniones cerradas y no cerradas "
            "según la principal barrera de avance identificada. "
            "Se excluyen reuniones sin resultado de venta válido."
        )
