"""Revisa los archivos que mandaron los bancos en un día.

    python3 procesar.py dias/2026-11-09
"""
import argparse
import re
import sys
from pathlib import Path

from control.dia import RAIZ, procesar_dia


def ejecutar(carpeta, salida):
    """Procesa un día y muestra un resumen en la terminal."""
    carpeta = carpeta.resolve()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", carpeta.name) or not (carpeta / "recepcion.csv").is_file():
        sys.exit(f"{carpeta} no es la carpeta de un día: debe llamarse AAAA-MM-DD y tener recepcion.csv")
    estados, posiciones = procesar_dia(carpeta, salida)
    por_resolver = sum(e["estado"] in ("falta", "revisar") for e in estados)
    print(f"{carpeta.name}: {len(posiciones)} posiciones confiables, {por_resolver} archivos por resolver")


def main():
    opciones = argparse.ArgumentParser(description="Revisa los archivos que mandaron los bancos en un día.")
    opciones.add_argument("carpeta", type=Path, help="carpeta del día, por ejemplo dias/2026-11-09")
    opciones.add_argument("--salida", type=Path, default=RAIZ / "salida")
    args = opciones.parse_args()
    ejecutar(args.carpeta, args.salida)


if __name__ == "__main__":
    main()
