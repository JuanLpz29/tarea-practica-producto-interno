"""Escenarios completos: cada prueba arma días de mentira y mira el resultado.

    python3 -m unittest discover tests
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from control.dia import procesar_dia  # noqa: E402
from lectores import FICHAS, leer  # noqa: E402

LOS_CINCO = [f"2026-11-{d:02}" for d in range(9, 14)]
LUNES = "2026-11-16"  # día inventado, posterior a los cinco de la tarea
ALERCE_16 = """Fecha;Cuenta;Nemotécnico;Cantidad;Precio;Moneda
16/11/2026;7001-1;COPEC;1.600;6.380,5;CLP
16/11/2026;7001-1;SQM-B;220;41.100,1;CLP
16/11/2026;7001-1;CHILE;95.000;129,1;CLP
16/11/2026;7001-1;CENCOSUD;3.500;2.310,5;CLP
16/11/2026;7001-2;FALABELLA;3.500;4.150,2;CLP
16/11/2026;7001-2;CMPC;4.500;1.480,3;CLP
16/11/2026;7001-2;BSANTANDER;120.000;57,9;CLP
16/11/2026;7001-2;ENELAM;25.000;92,5;CLP
"""
ALERCE_MOV_16 = "Fecha;Cuenta;Operación;Nemotécnico;Cantidad;Precio;Moneda\n"


class Escenarios(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        for dia in LOS_CINCO:  # solo estos: dias/ puede tener carpetas nuevas
            shutil.copytree(RAIZ / "dias" / dia, self.tmp / "dias" / dia)
        self.salida = self.tmp / "salida"

    def procesar(self, *dias):
        for dia in dias:
            estados, posiciones = procesar_dia(self.tmp / "dias" / dia, self.salida)
        return {e["archivo"] or (e["banco"], e["tipo"]): e for e in estados}, posiciones

    def los_cinco(self):
        return self.procesar(*LOS_CINCO)

    def dia_nuevo(self, archivos):
        carpeta = self.tmp / "dias" / LUNES
        (carpeta / "archivos").mkdir(parents=True)
        recepcion = "archivo,recibido_a_las,bytes\n"
        for nombre, texto in archivos.items():
            datos = texto.encode("cp1252")
            (carpeta / "archivos" / nombre).write_bytes(datos)
            recepcion += f"{nombre},08:00,{len(datos)}\n"
        (carpeta / "recepcion.csv").write_text(recepcion)
        return self.procesar(LUNES)

    def alerce_16(self, posiciones=ALERCE_16, movimientos=ALERCE_MOV_16):
        self.los_cinco()
        estados, filas = self.dia_nuevo({"ALERCE_POS_20261116.csv": posiciones,
                                         "ALERCE_MOV_20261116.csv": movimientos})
        return estados["ALERCE_POS_20261116.csv"], filas

    # Los cinco días de la tarea

    def test_dia_9_todo_recibido(self):
        estados, posiciones = self.procesar("2026-11-09")
        self.assertEqual({e["estado"] for e in estados.values()}, {"recibido"})
        self.assertEqual(len(posiciones), 20)
        copec = posiciones[0]
        self.assertEqual((copec["cantidad"], copec["precio"]), ("1600", "6359.0751"))

    def test_dia_10_falta_y_vacio(self):
        estados, _ = self.procesar("2026-11-09", "2026-11-10")
        self.assertEqual(estados["alerce", "posiciones"]["estado"], "falta")
        self.assertEqual(estados["CC_movimientos_10-11-2026.csv"]["estado"], "revisar")
        self.assertEqual(estados["CC_posiciones_10-11-2026.csv"]["estado"], "recibido")
        self.assertIn("No tenemos los movimientos", estados["CC_posiciones_10-11-2026.csv"]["motivo"])

    def test_dia_11_atrasado_reemplazado_y_feriado(self):
        estados, posiciones = self.procesar("2026-11-09", "2026-11-10", "2026-11-11")
        atrasado = estados["ALERCE_POS_20261110.csv"]
        self.assertEqual((atrasado["fecha"], atrasado["estado"]), ("2026-11-10", "recibido"))
        self.assertEqual(estados["CC_posiciones_11-11-2026.csv"]["estado"], "reemplazado")
        self.assertEqual(estados["CC_posiciones_11-11-2026_v2.csv"]["estado"], "recibido")
        self.assertEqual(estados["lingue", "posiciones"]["estado"], "no_esperado")
        self.assertEqual({p["fecha"] for p in posiciones}, {"2026-11-10", "2026-11-11"})

    def test_dia_12_archivo_antiguo_y_formato_nuevo(self):
        estados, posiciones = self.procesar(*LOS_CINCO[:4])
        self.assertEqual(estados["ALERCE_POS_20261112.csv"]["estado"], "revisar")
        self.assertEqual(estados["lingue-positions-2026-11-12.json"]["estado"], "revisar")
        self.assertEqual({p["banco"] for p in posiciones}, {"callecalle"})

    def test_dia_13_nada_confiable(self):
        estados, posiciones = self.los_cinco()
        self.assertIn("CENCOSUD", estados["ALERCE_POS_20261113.csv"]["motivo"])
        self.assertIn("CFISELVA", estados["CC_posiciones_13-11-2026.csv"]["motivo"])
        self.assertIn("debía tener 40 y trae 400", estados["lingue-positions-2026-11-13.json"]["motivo"])
        self.assertEqual(posiciones, [])

    # Un banco nuevo

    def test_un_banco_csv_nuevo_solo_necesita_su_ficha(self):
        ficha = {"formato": "csv", "separador": "|", "codificacion": "utf-8", "fecha": "%d-%m-%Y", "numero": "chileno",
                 "posiciones": {"Cliente": "cuenta", "Papel": "instrumento", "Saldo": "cantidad",
                                "Valor": "precio", "Divisa": "moneda", "Dia": "fecha"}}
        archivo = "Cliente|Papel|Saldo|Valor|Divisa|Dia\nU-1|COPEC|1.500|6.380,5|CLP|16-11-2026\n"
        with mock.patch.dict(FICHAS, ulmo=ficha):
            fechas, filas = leer("ulmo", "posiciones", archivo.encode())
        self.assertEqual(fechas, {date(2026, 11, 16)})
        self.assertEqual(filas, [{"cuenta": "U-1", "instrumento": "COPEC", "cantidad": Decimal("1500"),
                                  "precio": Decimal("6380.5"), "moneda": "CLP"}])

    # Los comandos

    def test_procesar_todos_da_lo_mismo_que_dia_por_dia(self):
        por_dia, todos = self.tmp / "por_dia", self.tmp / "todos"
        for carpeta in sorted((RAIZ / "dias").iterdir()):
            if carpeta.is_dir():
                self.comando("procesar.py", carpeta, "--salida", por_dia)
        self.comando("procesar_todos.py", "--salida", todos)
        contenido = lambda raiz: {p.relative_to(raiz): p.read_bytes() for p in raiz.rglob("*") if p.is_file()}
        self.assertTrue(contenido(todos))
        self.assertEqual(contenido(por_dia), contenido(todos))

    def comando(self, programa, *argumentos):
        subprocess.run([sys.executable, RAIZ / programa, *argumentos], check=True, capture_output=True)

    # Memoria

    def test_repetir_un_dia_da_lo_mismo_y_no_mira_el_futuro(self):
        self.los_cinco()
        antes = {p.relative_to(self.salida): p.read_bytes() for p in self.salida.rglob("*") if p.is_file()}
        self.procesar("2026-11-10")
        self.procesar("2026-11-13")
        despues = {p.relative_to(self.salida): p.read_bytes() for p in self.salida.rglob("*") if p.is_file()}
        self.assertEqual(antes, despues)

    def test_sin_dias_anteriores_no_confia(self):
        _, posiciones = self.procesar("2026-11-13")
        self.assertEqual(posiciones, [])

    # Un día nuevo

    def test_dia_nuevo_usa_los_movimientos_acumulados(self):
        estado, posiciones = self.alerce_16()
        self.assertEqual((estado["estado"], estado["motivo"]), ("recibido", ""))
        self.assertEqual(len(posiciones), 8)

    def test_precio_disparado(self):
        estado, posiciones = self.alerce_16(ALERCE_16.replace("6.380,5", "63.805"))
        self.assertEqual(estado["estado"], "revisar")
        self.assertIn("COPEC", estado["motivo"])
        self.assertEqual(posiciones, [])

    def test_precio_del_movimiento_no_se_parece(self):
        movimiento = ALERCE_MOV_16 + "16/11/2026;7001-1;COMPRA;COPEC;100;638,05;CLP\n"
        estado, _ = self.alerce_16(ALERCE_16.replace("COPEC;1.600", "COPEC;1.700"), movimiento)
        self.assertEqual(estado["estado"], "revisar")
        self.assertIn("precio de la compra o venta", estado["motivo"])

    def test_archivo_cortado_y_archivo_desconocido(self):
        self.los_cinco()
        self.dia_nuevo({"ALERCE_POS_20261116.csv": ALERCE_16, "otro.csv": "hola"})
        ruta = self.tmp / "dias" / LUNES / "archivos" / "ALERCE_POS_20261116.csv"
        ruta.write_bytes(ruta.read_bytes()[:-40])
        estados, posiciones = self.procesar(LUNES)
        self.assertIn("bytes", estados["ALERCE_POS_20261116.csv"]["motivo"])
        self.assertEqual((estados["otro.csv"]["banco"], estados["otro.csv"]["estado"]), ("", "revisar"))
        self.assertEqual(posiciones, [])


if __name__ == "__main__":
    unittest.main()
