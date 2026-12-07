import pandas as pd
import streamlit as st

from limpieza_datos import limpiar_datos


def mostrar_explorador(df):

    df = limpiar_datos(df.copy())

    st.header("Explorador de clientes")

    st.write(
        "Consulta las clasificaciones comerciales "
        "generadas automáticamente con IA."
    )

    datos = df[df["justificacion"].notna()].copy()

    if datos.empty:
        st.warning("Todavía no hay clientes clasificados.")
        return


    busqueda = st.text_input(
        "Buscar cliente",
        placeholder="Escribe el nombre de un cliente..."
    )

    if busqueda:
        datos = datos[
            datos["Nombre del cliente"]
            .str.contains(
                busqueda,
                case=False,
                na=False,
                regex=False
            )
        ]

    if datos.empty:
        st.info("No se encontraron clientes.")
        return


    st.subheader("Clientes")

    columnas = [
        "Nombre del cliente",
        "Vendedor Asignado",
        "Cierre",
        "necesidad_principal",
        "nivel_interes",
        "objecion_principal",
        "barrera_avance"
    ]

    st.dataframe(
        datos[columnas],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Mostrando {len(datos)} clientes clasificados."
    )

    st.divider()


    indice = st.selectbox(
        "Selecciona un cliente para ver su detalle",
        options=datos.index.tolist(),
        format_func=lambda i: (
            str(datos.loc[i, "Nombre del cliente"])
        )
    )

    cliente = datos.loc[indice]

    st.subheader(cliente["Nombre del cliente"])


    st.markdown("#### Información comercial")

    col1, col2 = st.columns(2)

    with col1:
        st.write(
            "**Ejecutivo comercial:**",
            cliente["Vendedor Asignado"]
        )

        st.write(
            "**Correo electrónico:**",
            cliente["Correo electrónico"]
        )

    with col2:
        cierre = cliente["Cierre"]

        if pd.isna(cierre):
            estado = "Sin información"
        elif cierre == 1:
            estado = "Venta cerrada"
        else:
            estado = "Venta no cerrada"

        st.write("**Resultado de venta:**", estado)

        st.write(
            "**Fecha de reunión:**",
            cliente["Fecha de la reunión de ventas"]
        )

    st.divider()


    st.markdown("#### Clasificación con IA")

    categorias = {
        "Necesidad principal": "necesidad_principal",
        "Problema principal": "problema_principal",
        "Nivel de interés": "nivel_interes",
        "Objeción principal": "objecion_principal",
        "Urgencia": "urgencia",
        "Rol del interlocutor": "rol_interlocutor",
        "Barrera para avanzar": "barrera_avance"
    }

    col1, col2 = st.columns(2)

    for posicion, (nombre, columna) in enumerate(
        categorias.items()
    ):
        valor = cliente[columna]

        if pd.isna(valor):
            valor = "No identificado"

        with (col1 if posicion % 2 == 0 else col2):
            st.markdown(f"**{nombre}**")
            st.write(valor)

    st.divider()


    st.markdown("#### Justificación de la IA")

    st.write(cliente["justificacion"])

    with st.expander("Ver transcripción original"):
        transcripcion = cliente[
            "Transcripción de la reunión de ventas"
        ]

        if pd.notna(transcripcion):
            st.write(transcripcion)
        else:
            st.info("No hay transcripción disponible.")
