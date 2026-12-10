import pandas as pd
import streamlit as st
from procesamiento.categorias import NOMBRES_CATEGORIAS


# Tarjetas categorías
def mostrar_tarjetas_clasificacion(resultado, prefijo):

    campos = list(NOMBRES_CATEGORIAS.items())

    col1, col2 = st.columns(2, gap="large")

    for posicion, (campo, nombre) in enumerate(campos[:6]):

        valor = resultado.get(campo, "No identificado")

        if pd.isna(valor):
            valor = "No identificado"

        columna = col1 if posicion % 2 == 0 else col2

        with columna:

            with st.container(
                border=True,
                key=f"{prefijo}_{campo}"
            ):

                st.markdown(f"**{nombre}**")
                st.write(valor)

    campo, nombre = campos[-1]

    valor = resultado.get(campo, "No identificado")

    if pd.isna(valor):
        valor = "No identificado"

    with st.container(
        border=True,
        key=f"{prefijo}_{campo}"
    ):

        st.markdown(f"**{nombre}**")
        st.write(valor)
