"""Convierte los archivos de cada banco al mismo tipo de fila.

`fichas.py` dice cómo escribe cada banco y `lectura.py` sabe leer CSV y JSON.
Nada se adivina: si el archivo no calza con la ficha, queda en `revisar`.
"""
from lectores.fichas import FICHAS
from lectores.lectura import FORMATOS, Problema, armar_fila, error_formato


def leer(banco, tipo, contenido):
    """Devuelve (fechas que trae el archivo, filas).

    Cada fila tiene cuenta, instrumento, cantidad, precio y moneda.
    En movimientos la cantidad lleva signo: compra suma, venta resta.
    """
    if not contenido.strip():
        raise Problema("El archivo llegó vacío, sin siquiera los títulos de las columnas.",
                       "Pedir al banco que lo reenvíe o confirme que no hubo operaciones.")
    if banco not in FICHAS:
        raise error_formato(f"No tenemos la ficha del banco {banco}.")
    ficha = FICHAS[banco]
    fechas, registros = FORMATOS[ficha["formato"]](ficha, tipo, contenido)
    filas = [armar_fila(r) for r in registros]
    if tipo == "posiciones":
        if not filas:
            raise error_formato("El archivo no trae ninguna posición.")
        claves = [(f["cuenta"], f["instrumento"]) for f in filas]
        repetidas = [c for c in claves if claves.count(c) > 1]
        if repetidas:
            raise error_formato(f"{' '.join(repetidas[0])} aparece más de una vez.")
    return fechas, filas
