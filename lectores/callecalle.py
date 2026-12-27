"""Callecalle: CSV con comas, punto decimal y fechas AAAA-MM-DD."""
import re
from decimal import Decimal

from lectores.comun import armar_fila, decodificar, error_formato, fecha, leer_tabla


def leer_callecalle(tipo, contenido):
    columnas = ["fecha", "cuenta", "instrumento", "mercado", "cantidad", "precio", "moneda"]
    if tipo == "movimientos":
        columnas = ["fecha", "cuenta", "operacion", "instrumento", "cantidad", "precio", "moneda"]
    tabla = leer_tabla(decodificar(contenido, "utf-8"), ",", columnas)
    fechas = {fecha(f["fecha"], "%Y-%m-%d") for f in tabla}
    return fechas, [armar_fila(f["cuenta"], f["instrumento"], numero_simple(f["cantidad"]),
                               numero_simple(f["precio"]), f["moneda"], f.get("operacion"))
                    for f in tabla]


def numero_simple(texto):
    """1250.5 usa punto decimal y no separa miles."""
    if not re.fullmatch(r"\d+(\.\d+)?", texto):
        raise error_formato(f"El número {texto!r} no tiene el formato habitual.")
    return Decimal(texto)
