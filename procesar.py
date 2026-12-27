"""Revisa los archivos que mandaron los bancos en un día.

    python3 procesar.py dias/2026-11-09     un día
    python3 procesar.py --todos             todas las carpetas de dias/, en orden
"""
import argparse
import csv
import re
import sys
from datetime import date
from pathlib import Path

from lectores import Problema, leer
from memoria import Memoria
from reglas import controlar_posiciones, es_habil
from vista import escribir_vista

RAIZ = Path(__file__).resolve().parent
COLUMNAS_ESTADO = ["fecha", "banco", "tipo", "archivo", "estado", "motivo", "accion"]
COLUMNAS_POSICIONES = ["fecha", "banco", "cuenta", "instrumento", "cantidad", "precio", "moneda"]


def procesar_dia(carpeta, salida):
    dia = date.fromisoformat(carpeta.name)
    esperados = leer_csv(RAIZ / "archivos_esperados.csv")
    feriados = {(f["pais"], date.fromisoformat(f["fecha"])): f["nombre"]
                for f in leer_csv(RAIZ / "feriados.csv")}
    memoria = Memoria(salida, dia)

    # 1. Identificar lo que llegó y agrupar las versiones de un mismo archivo.
    estados, grupos = [], {}
    for archivo in listar_recibidos(carpeta):
        esperado, fecha = identificar(archivo["nombre"], esperados)
        if esperado is None:
            estados.append(fila_estado(dia, "", "", archivo["nombre"], "revisar",
                                       "No reconocemos este archivo: su nombre no es de ningún banco.",
                                       "Averiguar quién lo envió y qué contiene."))
            continue
        archivo["fecha"] = fecha
        grupos.setdefault((esperado["tipo"], fecha, esperado["banco"]), (esperado, []))[1].append(archivo)

    # 2. Primero movimientos y después posiciones, de la fecha más antigua a la más nueva.
    for tipo, fecha, banco in sorted(grupos):
        esperado, versiones = grupos[tipo, fecha, banco]
        estados += resolver(versiones, esperado, dia, memoria, feriados)

    # 3. Lo que se esperaba hoy y no llegó.
    for e in esperados:
        if (e["tipo"], dia, e["banco"]) in grupos:
            continue
        if es_habil(dia, e["pais"], feriados):
            estados.append(fila_estado(dia, e["banco"], e["tipo"], "", "falta",
                                       f"No llegó. Debía estar a las {e['hora_limite']}.",
                                       "Pedir el archivo al banco."))
        else:
            razon = feriados.get((e["pais"], dia), "fin de semana")
            estados.append(fila_estado(dia, e["banco"], e["tipo"], "", "no_esperado",
                                       f"No había que esperarlo: {razon} ({e['pais']}).", ""))

    orden = [(e["banco"], e["tipo"]) for e in esperados] + [("", "")]
    estados.sort(key=lambda e: (orden.index((e["banco"], e["tipo"])), e["fecha"], e["archivo"]))
    posiciones = [dict(f, fecha=g["fecha"], banco=g["banco"], cantidad=f"{f['cantidad']:f}", precio=f"{f['precio']:f}")
                  for g in memoria.hoy["posiciones"] for f in g["filas"]]
    posiciones.sort(key=lambda p: (p["banco"], p["fecha"]))

    salida.mkdir(parents=True, exist_ok=True)
    escribir_csv(salida / f"estado_{dia}.csv", COLUMNAS_ESTADO, estados)
    escribir_csv(salida / f"posiciones_{dia}.csv", COLUMNAS_POSICIONES, posiciones)
    escribir_vista(salida, dia, esperados, estados, posiciones, memoria.pendientes(estados))
    memoria.guardar(estados)
    return estados, posiciones


def listar_recibidos(carpeta):
    """Une recepcion.csv con la carpeta archivos/, sin perder lo que esté solo en uno."""
    recepcion = {r["archivo"]: r for r in leer_csv(carpeta / "recepcion.csv")}
    en_carpeta = {p.name: p for p in (carpeta / "archivos").iterdir() if not p.name.startswith(".")}
    recibidos = []
    for nombre in sorted(set(recepcion) | set(en_carpeta)):
        registro = recepcion.get(nombre)
        contenido = en_carpeta[nombre].read_bytes() if nombre in en_carpeta else None
        problema = None
        if registro is None:
            problema = "El archivo está en la carpeta, pero no en el registro de recepción."
        elif contenido is None:
            problema = "El registro dice que llegó, pero el archivo no está en la carpeta."
        elif len(contenido) != int(registro["bytes"]):
            problema = (f"El archivo pesa {len(contenido)} bytes y el registro de recepción dice "
                        f"{registro['bytes']}: puede estar cortado o alterado.")
        recibidos.append({"nombre": nombre, "contenido": contenido, "problema": problema,
                          "hora": registro["recibido_a_las"] if registro else ""})
    return sorted(recibidos, key=lambda a: (a["hora"], a["nombre"]))


def identificar(nombre, esperados):
    """Busca a qué archivo esperado corresponde un nombre. Acepta sufijos como _v2."""
    for e in esperados:
        base, extension = e["nombre_archivo"].rsplit(".", 1)
        patron = re.escape(base).replace("AAAA", r"(?P<a>\d{4})").replace("MM", r"(?P<m>\d{2})").replace("DD", r"(?P<d>\d{2})")
        r = re.fullmatch(patron + r"([ _(-].*)?\." + extension, nombre)
        if r:
            try:
                return e, date(int(r["a"]), int(r["m"]), int(r["d"]))
            except ValueError:
                return None, None
    return None, None


def resolver(versiones, esperado, dia, memoria, feriados):
    """Usa la última versión recibida, solo si pasa todos los controles."""
    banco, tipo, fecha = esperado["banco"], esperado["tipo"], versiones[0]["fecha"]
    for v in versiones:
        try:
            v["filas"], v["nota"] = controlar(v, esperado, dia, memoria, feriados)
            v["fallo"] = None
        except Problema as p:
            v["fallo"] = p

    ultima = versiones[-1]
    estados = []
    for v in versiones:
        fallo = v["fallo"]
        if v is ultima and not fallo:
            memoria.recordar(tipo, banco, fecha, v["filas"])
            estado, motivo, accion = "recibido", v["nota"], ""
        elif not ultima["fallo"]:
            estado, accion = "reemplazado", ""
            motivo = f"Se usa {ultima['nombre']}, que llegó después y pasó los controles."
            if fallo:
                motivo += f" Problema de este archivo: {fallo.motivo}"
        elif fallo:
            estado, motivo, accion = "revisar", fallo.motivo, fallo.accion
        else:
            estado = "revisar"
            motivo = f"Llegó después otra versión ({ultima['nombre']}) que no pasó los controles."
            accion = "Preguntar al banco cuál de las versiones es la correcta."
        estados.append(fila_estado(fecha, banco, tipo, v["nombre"], estado, motivo, accion))
    return estados


def controlar(archivo, esperado, dia, memoria, feriados):
    """Devuelve (filas, nota) si el archivo se puede usar. Si no, lanza Problema."""
    banco, tipo, fecha = esperado["banco"], esperado["tipo"], archivo["fecha"]
    if archivo["problema"]:
        raise Problema(archivo["problema"], "Pedir al banco que lo reenvíe y avisar a soporte.")
    if fecha > dia:
        raise Problema(f"El nombre trae una fecha futura ({fecha:%d-%m-%Y}).", "Confirmar la fecha con el banco.")

    fechas, filas = leer(banco, tipo, archivo["contenido"])
    if fechas - {fecha}:
        otras = " y ".join(f"{f:%d-%m-%Y}" for f in sorted(fechas - {fecha}))
        raise Problema(f"El nombre dice {fecha:%d-%m-%Y}, pero adentro vienen datos del {otras}.",
                       f"Pedir al banco el archivo del {fecha:%d-%m-%Y}. No usar este.")

    ya_usado = getattr(memoria, tipo).get((banco, fecha))
    if ya_usado is not None and ya_usado != filas:
        raise Problema(f"Ya habíamos aceptado otro archivo del {fecha:%d-%m-%Y} con datos distintos.",
                       "Preguntar al banco cuál es el correcto y avisar a quienes ya usaron el anterior.")

    notas = []
    if fecha < dia:
        notas.append(f"Llegó atrasado, el {dia:%d-%m}.")
    elif archivo["hora"] > esperado["hora_limite"]:
        notas.append(f"Llegó a las {archivo['hora']}, después de la hora límite ({esperado['hora_limite']}).")
    if tipo == "posiciones":
        notas.append(controlar_posiciones(filas, banco, esperado["pais"], fecha, memoria, feriados))
    elif not filas:
        notas.append("El banco informa que no hubo compras ni ventas.")
    return filas, " ".join(n for n in notas if n)


def fila_estado(fecha, banco, tipo, archivo, estado, motivo, accion):
    return dict(zip(COLUMNAS_ESTADO, (str(fecha), banco, tipo, archivo, estado, motivo, accion)))


def leer_csv(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def escribir_csv(ruta, columnas, filas):
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, columnas, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(filas)


def main():
    opciones = argparse.ArgumentParser(description="Revisa los archivos que mandaron los bancos en un día.")
    opciones.add_argument("carpeta", nargs="?", type=Path, help="carpeta del día, por ejemplo dias/2026-11-09")
    opciones.add_argument("--todos", action="store_true", help="procesa todas las carpetas de dias/, en orden")
    opciones.add_argument("--salida", type=Path, default=RAIZ / "salida")
    args = opciones.parse_args()
    if args.todos == bool(args.carpeta):
        opciones.error("indica la carpeta de un día o usa --todos")

    carpetas = sorted(p for p in (RAIZ / "dias").iterdir() if p.is_dir()) if args.todos else [args.carpeta.resolve()]
    for carpeta in carpetas:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", carpeta.name) or not (carpeta / "recepcion.csv").is_file():
            sys.exit(f"{carpeta} no es la carpeta de un día: debe llamarse AAAA-MM-DD y tener recepcion.csv")
        estados, posiciones = procesar_dia(carpeta, args.salida)
        por_resolver = sum(e["estado"] in ("falta", "revisar") for e in estados)
        print(f"{carpeta.name}: {len(posiciones)} posiciones confiables, {por_resolver} archivos por resolver")
    print(f"Resultados en {args.salida}")


if __name__ == "__main__":
    main()
