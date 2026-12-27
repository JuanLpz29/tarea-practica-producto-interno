"""Procesa todas las carpetas de dias/, de la más antigua a la más nueva.

    python3 procesar_todos.py
"""
import argparse
from pathlib import Path

from procesar import RAIZ, ejecutar


def main():
    opciones = argparse.ArgumentParser(description="Procesa todos los días, en orden.")
    opciones.add_argument("--salida", type=Path, default=RAIZ / "salida")
    args = opciones.parse_args()
    for carpeta in sorted(p for p in (RAIZ / "dias").iterdir() if p.is_dir()):
        ejecutar(carpeta, args.salida)


if __name__ == "__main__":
    main()
