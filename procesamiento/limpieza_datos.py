import pandas as pd
import unicodedata


# Deja los nombres en el mismo formato
def estandarizar_nombre(nombre):

    if pd.isna(nombre):
        return pd.NA

    return " ".join(str(nombre).split()).title()


# Deja todas las fechas en el mismo formato
def formatear_fecha(fecha):
    if pd.isna(fecha) or str(fecha).strip() == "":
        return "No disponible"

    fecha = pd.to_datetime(fecha, errors="coerce")

    if pd.isna(fecha):
        return "No disponible"

    meses = [
        "enero", "febrero", "marzo", "abril",
        "mayo", "junio", "julio", "agosto",
        "septiembre", "octubre", "noviembre", "diciembre"
    ]

    return f"{fecha.day} de {meses[fecha.month - 1]} de {fecha.year}"


# Normaliza los nombres para compararlos 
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


# Limpia y unifica los datos de las reuniones
def limpiar_datos(df):
    df = df.copy()

    for columna in df.select_dtypes(include="object").columns:
        df[columna] = df[columna].apply(
            lambda valor: valor.strip()
            if isinstance(valor, str) else valor
        )

    equivalencias_cierre = {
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
        .map(equivalencias_cierre)
        .astype("Int64")
    )

    columna = "Vendedor Asignado"

    df[columna] = df[columna].apply(
        estandarizar_nombre
    )

    nombres = df[columna].dropna().unique()

    equivalencias_nombres = {}

    for nombre in nombres:
        clave = clave_nombre(nombre)

        if clave not in equivalencias_nombres:
            equivalencias_nombres[clave] = nombre

    df[columna] = df[columna].apply(
        lambda nombre: (
            equivalencias_nombres[clave_nombre(nombre)]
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
