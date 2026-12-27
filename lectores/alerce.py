"""Alerce: CSV con punto y coma, coma decimal y fechas DD/MM/AAAA."""
import re
from decimal import Decimal

from lectores.comun import armar_fila, decodificar, error_formato, fecha, leer_tabla


def leer_alerce(tipo, contenido):
    columnas = ["Fecha", "Cuenta", "Nemotécnico", "Cantidad", "Precio", "Moneda"]
    if tipo == "movimientos":
        columnas.insert(2, "Operación")
    tabla = leer_tabla(decodificar(contenido, "cp1252"), ";", columnas)
    fechas = {fecha(f["Fecha"], "%d/%m/%Y") for f in tabla}
    return fechas, [armar_fila(f["Cuenta"], f["Nemotécnico"], numero_chileno(f["Cantidad"]),
                               numero_chileno(f["Precio"]), f["Moneda"], f.get("Operación"))
                    for f in tabla]


def numero_chileno(texto):
    """1.600 son mil seiscientos; 6.359,0751 usa coma decimal."""
    if not re.fullmatch(r"(\d{1,3}(\.\d{3})+|\d+)(,\d+)?", texto):
        raise error_formato(f"El número {texto!r} no tiene el formato habitual.")
    return Decimal(texto.replace(".", "").replace(",", "."))
