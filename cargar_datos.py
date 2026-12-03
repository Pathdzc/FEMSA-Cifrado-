"""
Lee el archivo de datos, sea CSV o Excel.

Todo se lee como TEXTO para no alterar ningún valor
(por ejemplo, que "No disponible" o una celda vacía no se conviertan en otra cosa).

Si el archivo trae títulos o filas vacías antes de los encabezados,
se busca automáticamente la fila donde aparece "EquipoID".
"""
import pandas as pd

COLUMNA_ANCLA = "EquipoID"
MAX_FILAS_BUSQUEDA = 30


def _limpiar(df):
    df.columns = [str(c).strip() for c in df.columns]
    # Quita columnas sin nombre (vacías) que Excel a veces agrega
    df = df.loc[:, [c != "" and not c.startswith("Unnamed") for c in df.columns]]
    # Quita filas completamente vacías
    df = df[~(df == "").all(axis=1)]
    return df.reset_index(drop=True)


def _leer_excel(ruta):
    hojas = pd.read_excel(ruta, sheet_name=None, header=None,
                          dtype=str, keep_default_na=False)
    for crudo in hojas.values():
        for i in range(min(MAX_FILAS_BUSQUEDA, len(crudo))):
            fila = [str(v).strip() for v in crudo.iloc[i]]
            if COLUMNA_ANCLA in fila:
                df = crudo.iloc[i + 1:].copy()
                df.columns = fila
                return _limpiar(df)
    # Si no se encontró, se lee como antes y la validación de columnas avisará
    return pd.read_excel(ruta, dtype=str, keep_default_na=False)


def _leer_csv(ruta, encoding):
    with open(ruta, encoding=encoding) as f:
        lineas = [next(f, "") for _ in range(MAX_FILAS_BUSQUEDA)]
    salto = next((i for i, linea in enumerate(lineas) if COLUMNA_ANCLA in linea), 0)
    df = pd.read_csv(ruta, dtype=str, keep_default_na=False, sep=None,
                     engine="python", encoding=encoding, skiprows=salto)
    return _limpiar(df)


def cargar_datos(ruta):
    if ruta.lower().endswith((".xlsx", ".xls")):
        return _leer_excel(ruta)

    # CSV: detecta solo si el separador es coma o punto y coma (Excel en español usa ";")
    try:
        return _leer_csv(ruta, "utf-8-sig")
    except UnicodeDecodeError:
        # Algunos CSV guardados desde Excel en Windows usan otra codificación
        return _leer_csv(ruta, "latin-1")