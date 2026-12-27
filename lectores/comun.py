"""Lo que comparten los lectores de todos los bancos."""
import csv
import io
from datetime import datetime
from decimal import Decimal


class Problema(Exception):
    """Algo que impide confiar en un archivo, explicado para back office."""

    def __init__(self, motivo, accion):
        super().__init__(motivo)
        self.motivo = motivo
        self.accion = accion


def error_formato(motivo):
    return Problema(motivo, "Pedir al banco que confirme el formato o reenvíe el archivo. No usarlo mientras tanto.")


SIGNO = {"COMPRA": 1, "BUY": 1, "VENTA": -1, "SELL": -1}


def armar_fila(cuenta, instrumento, cantidad, precio, moneda, operacion=None):
    if not all(isinstance(t, str) and t.strip() for t in (cuenta, instrumento, moneda)):
        raise error_formato("Hay una fila sin cuenta, instrumento o moneda.")
    if not isinstance(cantidad, Decimal) or not isinstance(precio, Decimal) or cantidad < 0 or precio <= 0:
        raise error_formato(f"La cantidad o el precio de {cuenta} {instrumento} no es válido.")
    if operacion is not None:
        if operacion not in SIGNO:
            raise error_formato(f"No conocemos la operación {operacion!r}.")
        cantidad *= SIGNO[operacion]
    return {"cuenta": cuenta, "instrumento": instrumento, "cantidad": cantidad,
            "precio": precio, "moneda": moneda}


def decodificar(contenido, codificacion):
    try:
        return contenido.decode(codificacion)
    except UnicodeDecodeError:
        raise error_formato("El archivo trae caracteres que no se pueden leer.")


def leer_tabla(texto, separador, columnas):
    filas = [f for f in csv.reader(io.StringIO(texto, newline=""), delimiter=separador) if f]
    if filas[0] != columnas:
        raise error_formato("Los títulos de las columnas no son los habituales.")
    for n, fila in enumerate(filas[1:], start=2):
        # DECISIÓN: una sola fila mala retiene el archivo completo.
        if len(fila) != len(columnas):
            raise error_formato(f"La línea {n} ({' '.join(fila[1:3])}) trae {len(fila)} datos "
                                f"en vez de {len(columnas)}.")
    return [dict(zip(columnas, fila)) for fila in filas[1:]]


def fecha(texto, formato):
    try:
        return datetime.strptime(texto, formato).date()
    except ValueError:
        raise error_formato(f"La fecha {texto!r} no tiene el formato habitual.")
