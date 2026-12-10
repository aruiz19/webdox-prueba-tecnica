import pandas as pd
import streamlit as st
from procesamiento.limpieza_datos import limpiar_datos, formatear_fecha
from interfaz.componentes import mostrar_tarjetas_clasificacion


# Permite buscar clientes y consultar el detalle de sus reuniones y clasificaciones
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

    # Filtra los clientes según el nombre ingresado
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

    # Muestra la tabla de clientes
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
        datos[columnas].rename(columns={
            "Nombre del cliente": "Cliente",
            "Vendedor Asignado": "Ejecutivo comercial",
            "Cierre": "Resultado de venta",
            "necesidad_principal": "Necesidad principal",
            "nivel_interes": "Nivel de interés",
            "objecion_principal": "Objeción principal",
            "barrera_avance": "Barrera de avance"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Mostrando {len(datos)} clientes clasificados."
    )

    st.divider()

    # Muestra la información y clasificación del cliente seleccionado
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
            formatear_fecha(cliente["Fecha de la reunión de ventas"])
        )

    st.divider()

    st.markdown("#### Clasificación con IA")

    mostrar_tarjetas_clasificacion(
        cliente,
        prefijo="explorador"
    )

    st.divider()

    st.markdown("#### Justificación de la IA")

    with st.container(border=True):
        justificacion = cliente["justificacion"]

        if pd.notna(justificacion):
            st.write(justificacion)
        else:
            st.info("No hay justificación disponible.")

    with st.expander("Ver transcripción original"):

        transcripcion = cliente[
            "Transcripción de la reunión de ventas"
        ]

        if pd.notna(transcripcion):
            st.write(transcripcion)
        else:
            st.info("No hay transcripción disponible.")
