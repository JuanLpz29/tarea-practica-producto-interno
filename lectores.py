"""Un lector por banco. Convierte cada formato al mismo tipo de fila.

Ningún lector adivina: si el formato no es exactamente el conocido, lanza
Problema y el archivo queda en `revisar`.
"""
import csv
import io
import json
import re
from datetime import datetime
from decimal import Decimal

# DECISIÓN PROVISORIA: el 12-11 Lingue mandó `units` en vez de `quantity`.
# False = queda en revisar. True = se acepta como si dijera `quantity`.
LINGUE_ACEPTA_UNITS = False


class Problema(Exception):
    """Algo que impide confiar en un archivo, explicado para back office."""

    def __init__(self, motivo, accion):
        super().__init__(motivo)
        self.motivo = motivo
        self.accion = accion


def error_formato(motivo):
    return Problema(motivo, "Pedir al banco que confirme el formato o reenvíe el archivo. No usarlo mientras tanto.")


def leer(banco, tipo, contenido):
    """Devuelve (fechas que trae el archivo, filas).

    Cada fila tiene cuenta, instrumento, cantidad, precio y moneda.
    En movimientos la cantidad lleva signo: compra suma, venta resta.
    """
    if not contenido.strip():
        raise Problema("El archivo llegó vacío, sin siquiera los títulos de las columnas.",
                       "Pedir al banco que lo reenvíe o confirme que no hubo operaciones.")
    if banco not in LECTORES:
        raise error_formato(f"No tenemos un lector para el banco {banco}.")
    fechas, filas = LECTORES[banco](tipo, contenido)
    if tipo == "posiciones":
        if not filas:
            raise error_formato("El archivo no trae ninguna posición.")
        claves = [(f["cuenta"], f["instrumento"]) for f in filas]
        repetidas = [c for c in claves if claves.count(c) > 1]
        if repetidas:
            raise error_formato(f"{' '.join(repetidas[0])} aparece más de una vez.")
    return fechas, filas


def leer_alerce(tipo, contenido):
    columnas = ["Fecha", "Cuenta", "Nemotécnico", "Cantidad", "Precio", "Moneda"]
    if tipo == "movimientos":
        columnas.insert(2, "Operación")
    tabla = leer_tabla(decodificar(contenido, "cp1252"), ";", columnas)
    fechas = {fecha(f["Fecha"], "%d/%m/%Y") for f in tabla}
    return fechas, [armar_fila(f["Cuenta"], f["Nemotécnico"], numero_chileno(f["Cantidad"]),
                               numero_chileno(f["Precio"]), f["Moneda"], f.get("Operación"))
                    for f in tabla]


def leer_callecalle(tipo, contenido):
    columnas = ["fecha", "cuenta", "instrumento", "mercado", "cantidad", "precio", "moneda"]
    if tipo == "movimientos":
        columnas = ["fecha", "cuenta", "operacion", "instrumento", "cantidad", "precio", "moneda"]
    tabla = leer_tabla(decodificar(contenido, "utf-8"), ",", columnas)
    fechas = {fecha(f["fecha"], "%Y-%m-%d") for f in tabla}
    return fechas, [armar_fila(f["cuenta"], f["instrumento"], numero_simple(f["cantidad"]),
                               numero_simple(f["precio"]), f["moneda"], f.get("operacion"))
                    for f in tabla]


def leer_lingue(tipo, contenido):
    lista = "positions" if tipo == "posiciones" else "transactions"
    campos = {"account", "symbol", "quantity", "price", "currency"}
    if tipo == "movimientos":
        campos.add("side")
    try:
        datos = json.loads(contenido, parse_float=Decimal, parse_int=Decimal)
        fechas, registros = {fecha(datos["asOf"], "%Y-%m-%d")}, datos[lista]
        filas = []
        for r in registros:
            if LINGUE_ACEPTA_UNITS and "units" in r and "quantity" not in r:
                r["quantity"] = r.pop("units")
            if set(r) != campos:
                falta, sobra = sorted(campos - set(r)), sorted(set(r) - campos)
                raise error_formato("El banco cambió los campos del archivo. "
                                    f"Falta: {', '.join(falta) or 'nada'}. Nuevo: {', '.join(sobra) or 'nada'}.")
            filas.append(armar_fila(r["account"], r["symbol"], r["quantity"], r["price"],
                                    r["currency"], r.get("side")))
    except (ValueError, KeyError, TypeError, AttributeError):
        raise error_formato("El archivo está incompleto o no tiene la estructura habitual.")
    return fechas, filas


# Para agregar un banco: escribir su lector y sumarlo aquí.
LECTORES = {"alerce": leer_alerce, "callecalle": leer_callecalle, "lingue": leer_lingue}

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
        # DECISIÓN PROVISORIA: una sola fila mala retiene el archivo completo.
        if len(fila) != len(columnas):
            raise error_formato(f"La línea {n} ({' '.join(fila[1:3])}) trae {len(fila)} datos "
                                f"en vez de {len(columnas)}.")
    return [dict(zip(columnas, fila)) for fila in filas[1:]]


def fecha(texto, formato):
    try:
        return datetime.strptime(texto, formato).date()
    except ValueError:
        raise error_formato(f"La fecha {texto!r} no tiene el formato habitual.")


def numero_chileno(texto):
    """1.600 son mil seiscientos; 6.359,0751 usa coma decimal."""
    if not re.fullmatch(r"(\d{1,3}(\.\d{3})+|\d+)(,\d+)?", texto):
        raise error_formato(f"El número {texto!r} no tiene el formato habitual.")
    return Decimal(texto.replace(".", "").replace(",", "."))


def numero_simple(texto):
    """1250.5 usa punto decimal y no separa miles."""
    if not re.fullmatch(r"\d+(\.\d+)?", texto):
        raise error_formato(f"El número {texto!r} no tiene el formato habitual.")
    return Decimal(texto)
