"""Decide si las posiciones de un archivo son confiables.

Regla central: última posición confiable + compras - ventas = posición de hoy.
"""
from datetime import date, timedelta
from decimal import Decimal

from lectores import Problema

PRIMER_DIA = date(2026, 11, 9)          # el único día en que no hay con qué comparar
CAMBIO_MAXIMO_DIARIO = Decimal("0.25")  # precio de hoy contra el último confiable
DIFERENCIA_MAXIMA_MOV = Decimal("0.10") # precio de una compra o venta contra el de la posición

# DECISIÓN PROVISORIA: si no tenemos los movimientos pero las cantidades no
# cambiaron, se publica con una nota. False = queda en revisar.
PUBLICAR_SIN_MOVIMIENTOS = True


def es_habil(dia, pais, feriados):
    return dia.weekday() < 5 and (pais, dia) not in feriados


def controlar_posiciones(filas, banco, pais, dia, memoria, feriados):
    """Devuelve una nota (puede ser vacía) o lanza Problema."""
    fecha_base, base = memoria.ultima_posicion(banco, dia)
    if base is None:
        if dia == PRIMER_DIA:
            return "Primer día: no hay un día anterior con que comparar."
        raise Problema("No tenemos una posición anterior confiable con que comparar.",
                       "Avisar a soporte: hay que procesar primero los días anteriores.")

    movimientos, sin_movimientos = [], []
    d = fecha_base + timedelta(days=1)
    while d <= dia:
        if (banco, d) in memoria.movimientos:
            movimientos += memoria.movimientos[banco, d]
        elif es_habil(d, pais, feriados):
            sin_movimientos.append(d)
        d += timedelta(days=1)

    hoy = {(f["cuenta"], f["instrumento"]): f for f in filas}
    antes = {(f["cuenta"], f["instrumento"]): f for f in base}
    dias_faltantes = " y ".join(f"{d:%d-%m}" for d in sin_movimientos)

    diferencias = comparar_cantidades(hoy, antes, movimientos)
    if diferencias:
        motivo = f"No calza con lo que había el {fecha_base:%d-%m} más las compras y ventas: {diferencias}."
        if sin_movimientos:
            motivo += f" Además, no tenemos los movimientos del {dias_faltantes}."
        raise Problema(motivo, "Preguntar al banco cuál es el dato correcto y pedir el archivo corregido. "
                               "No usar estas posiciones.")
    controlar_precios(hoy, antes, movimientos)

    if sin_movimientos:
        nota = (f"No tenemos los movimientos del {dias_faltantes}, pero las cantidades "
                f"calzan con las del {fecha_base:%d-%m}.")
        if not PUBLICAR_SIN_MOVIMIENTOS:
            raise Problema(nota, "Esperar los movimientos antes de usar estas posiciones.")
        return nota
    return ""


def comparar_cantidades(hoy, antes, movimientos):
    """Devuelve las diferencias en palabras, o un texto vacío si todo calza."""
    esperado = {clave: f["cantidad"] for clave, f in antes.items()}
    for m in movimientos:
        clave = (m["cuenta"], m["instrumento"])
        esperado[clave] = esperado.get(clave, Decimal(0)) + m["cantidad"]

    faltan, distintas = [], []
    for clave in sorted(set(esperado) | set(hoy)):
        debia = esperado.get(clave, Decimal(0))
        nombre = " ".join(clave)
        if clave not in hoy:
            if debia != 0:
                faltan.append(nombre)
        elif hoy[clave]["cantidad"] != debia:
            distintas.append(f"{nombre} debía tener {legible(debia)} y trae {legible(hoy[clave]['cantidad'])}")
    partes = []
    if distintas:
        partes.append(resumir(distintas))
    if faltan:
        partes.append(f"no vienen {resumir(faltan)}")
    return "; ".join(partes)


def controlar_precios(hoy, antes, movimientos):
    accion = "Confirmar los precios con el banco antes de usar estas posiciones."
    comunes = [c for c in hoy if c in antes]
    for clave in comunes:
        nombre, ahora, previo = " ".join(clave), hoy[clave], antes[clave]
        if ahora["moneda"] != previo["moneda"]:
            raise Problema(f"{nombre} cambió de moneda: {previo['moneda']} a {ahora['moneda']}.", accion)
        if lejos(ahora["precio"], previo["precio"], CAMBIO_MAXIMO_DIARIO):
            raise Problema(f"El precio de {nombre} pasó de {legible(previo['precio'])} "
                           f"a {legible(ahora['precio'])}, un cambio demasiado grande.", accion)
    if comunes and all(hoy[c]["precio"] == antes[c]["precio"] for c in comunes):
        raise Problema("Todos los precios son idénticos a los del último día: "
                       "puede ser un archivo antiguo con la fecha cambiada.", accion)
    for m in movimientos:
        clave = (m["cuenta"], m["instrumento"])
        referencia = hoy.get(clave) or antes.get(clave)
        if referencia and (m["moneda"] != referencia["moneda"]
                           or lejos(m["precio"], referencia["precio"], DIFERENCIA_MAXIMA_MOV)):
            raise Problema(f"El precio de la compra o venta de {' '.join(clave)} "
                           "no se parece al de la posición.", accion)


def lejos(a, b, limite):
    return abs(a - b) > b * limite


def resumir(textos, maximo=3):
    extra = len(textos) - maximo
    return ", ".join(textos[:maximo]) + (f" y {extra} más" if extra > 0 else "")


def legible(numero):
    """Número para personas: 1.250,5"""
    return f"{numero:,f}".translate(str.maketrans(",.", ".,"))
