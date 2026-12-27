"""Un lector por banco. Convierte cada formato al mismo tipo de fila.

Ningún lector adivina: si el formato no es exactamente el conocido, lanza
Problema y el archivo queda en `revisar`.
"""
from lectores.alerce import leer_alerce
from lectores.callecalle import leer_callecalle
from lectores.comun import Problema, error_formato
from lectores.lingue import leer_lingue

# Para agregar un banco: escribir su lector y sumarlo aquí.
LECTORES = {"alerce": leer_alerce, "callecalle": leer_callecalle, "lingue": leer_lingue}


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
