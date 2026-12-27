"""Lingue: JSON con los campos en inglés."""
import json
from decimal import Decimal

from lectores.comun import armar_fila, error_formato, fecha

# DECISIÓN: el 12-11 Lingue mandó `units` en vez de `quantity`.
# False = queda en revisar. True = se acepta como si dijera `quantity`.
LINGUE_ACEPTA_UNITS = False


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
