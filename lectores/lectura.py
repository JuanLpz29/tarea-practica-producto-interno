"""Lee CSV y JSON según la ficha del banco. No conoce a ningún banco en particular."""
import csv
import io
import json
import re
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


def leer_csv(ficha, tipo, contenido):
    campos = ficha[tipo]
    try:
        texto = contenido.decode(ficha["codificacion"])
    except UnicodeDecodeError:
        raise error_formato("El archivo trae caracteres que no se pueden leer.")
    titulos, *lineas = [f for f in csv.reader(io.StringIO(texto, newline=""), delimiter=ficha["separador"]) if f]
    if titulos != list(campos):
        raise error_formato("Los títulos de las columnas no son los habituales.")

    fechas, registros = set(), []
    for n, linea in enumerate(lineas, start=2):
        # DECISIÓN: una sola fila mala retiene el archivo completo.
        if len(linea) != len(campos):
            raise error_formato(f"La línea {n} ({' '.join(linea[1:3])}) trae {len(linea)} datos "
                                f"en vez de {len(campos)}.")
        registro = dict(zip(campos.values(), linea))
        fechas.add(leer_fecha(registro["fecha"], ficha["fecha"]))
        for campo in ("cantidad", "precio"):
            registro[campo] = leer_numero(registro[campo], ficha["numero"])
        registros.append(registro)
    return fechas, registros


def leer_json(ficha, tipo, contenido):
    campos = ficha[tipo]
    try:
        datos = json.loads(contenido, parse_float=Decimal, parse_int=Decimal)
        fechas = {leer_fecha(datos[ficha["campo_fecha"]], ficha["fecha"])}
        registros = []
        for original in datos[ficha["listas"][tipo]]:
            falta, sobra = sorted(set(campos) - set(original)), sorted(set(original) - set(campos))
            if falta or sobra:
                raise error_formato("El banco cambió los campos del archivo. "
                                    f"Falta: {', '.join(falta) or 'nada'}. Nuevo: {', '.join(sobra) or 'nada'}.")
            registros.append({nuestro: original[suyo] for suyo, nuestro in campos.items()})
    except (ValueError, KeyError, TypeError):
        raise error_formato("El archivo está incompleto o no tiene la estructura habitual.")
    return fechas, registros


FORMATOS = {"csv": leer_csv, "json": leer_json}

SIGNO = {"COMPRA": 1, "BUY": 1, "VENTA": -1, "SELL": -1}

NUMEROS = {
    "chileno": r"(\d{1,3}(\.\d{3})+|\d+)(,\d+)?",  # 1.600 son mil seiscientos; 6.359,0751 usa coma decimal
    "simple": r"\d+(\.\d+)?",                      # 1250.5 usa punto decimal y no separa miles
}


def leer_numero(texto, estilo):
    if not re.fullmatch(NUMEROS[estilo], texto):
        raise error_formato(f"El número {texto!r} no tiene el formato habitual.")
    if estilo == "chileno":
        texto = texto.replace(".", "").replace(",", ".")
    return Decimal(texto)


def leer_fecha(texto, formato):
    try:
        return datetime.strptime(texto, formato).date()
    except ValueError:
        raise error_formato(f"La fecha {texto!r} no tiene el formato habitual.")


def armar_fila(registro):
    """Revisa los datos de un registro y deja solo los campos que usamos."""
    cuenta, instrumento, cantidad, precio, moneda = (
        registro[c] for c in ("cuenta", "instrumento", "cantidad", "precio", "moneda"))
    if not all(isinstance(t, str) and t.strip() for t in (cuenta, instrumento, moneda)):
        raise error_formato("Hay una fila sin cuenta, instrumento o moneda.")
    if not isinstance(cantidad, Decimal) or not isinstance(precio, Decimal) or cantidad < 0 or precio <= 0:
        raise error_formato(f"La cantidad o el precio de {cuenta} {instrumento} no es válido.")
    if "operacion" in registro:
        if registro["operacion"] not in SIGNO:
            raise error_formato(f"No conocemos la operación {registro['operacion']!r}.")
        cantidad *= SIGNO[registro["operacion"]]
    return {"cuenta": cuenta, "instrumento": instrumento, "cantidad": cantidad,
            "precio": precio, "moneda": moneda}
