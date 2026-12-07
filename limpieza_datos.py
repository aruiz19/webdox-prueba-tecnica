import pandas as pd
import unicodedata


def estandarizar_nombre(nombre):

    if pd.isna(nombre):
        return pd.NA

    nombre = " ".join(str(nombre).split())

    nombre = nombre.title()

    return nombre


def clave_nombre(nombre):

    if pd.isna(nombre):
        return None

    nombre = unicodedata.normalize(
        "NFKD", str(nombre)
    )

    nombre = "".join(
        caracter for caracter in nombre
        if not unicodedata.combining(caracter)
    )

    return " ".join(nombre.casefold().split())


def limpiar_datos(df):
    df = df.copy()

    for columna in df.select_dtypes(include="object").columns:
        df[columna] = df[columna].apply(
            lambda valor: valor.strip()
            if isinstance(valor, str) else valor
        )

    equivalencias = {
        "1": 1,
        "1.0": 1,
        "sí": 1,
        "si": 1,
        "0": 0,
        "0.0": 0,
        "no": 0,
    }

    df["Cierre"] = (
        df["Cierre"]
        .astype("string")
        .str.strip()
        .str.lower()
        .map(equivalencias)
        .astype("Int64")
    )

    columna = "Vendedor Asignado"

    df[columna] = df[columna].apply(
        estandarizar_nombre
    )

    nombres = df[columna].dropna().unique()

    equivalencias = {}

    for nombre in nombres:
        clave = clave_nombre(nombre)

        if clave not in equivalencias:
            equivalencias[clave] = nombre

    df[columna] = df[columna].apply(
        lambda nombre: (
            equivalencias[clave_nombre(nombre)]
            if pd.notna(nombre)
            else pd.NA
        )
    )

    df["Vendedor Asignado"] = (
        df["Vendedor Asignado"]
        .astype("string")
        .str.strip()
        .replace({
            "C. Mendoza": "Carlos Mendoza"
        })
    )

    return df
