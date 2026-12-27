"""Leer y escribir archivos CSV."""
import csv


def leer_csv(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def escribir_csv(ruta, columnas, filas):
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, columnas, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(filas)
