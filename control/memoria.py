"""Lo que el programa recuerda entre días: un JSON por día en salida/memoria/.

Al procesar un día solo se leen los anteriores. Por eso repetirlo da lo mismo.
"""
import json
from datetime import date
from decimal import Decimal


class Memoria:
    def __init__(self, carpeta, dia):
        self.ruta = carpeta / "memoria" / f"{dia}.json"
        self.posiciones = {}   # (banco, fecha) -> filas confiables
        self.movimientos = {}  # (banco, fecha) -> filas confiables
        self.estados = []      # filas de estado de los días anteriores
        self.hoy = {"posiciones": [], "movimientos": []}
        for ruta in sorted(self.ruta.parent.glob("*.json")):
            if ruta.stem < str(dia):
                self._cargar(json.loads(ruta.read_text(encoding="utf-8")))

    def _cargar(self, datos):
        for tipo in ("posiciones", "movimientos"):
            for grupo in datos[tipo]:
                filas = [dict(f, cantidad=Decimal(f["cantidad"]), precio=Decimal(f["precio"]))
                         for f in grupo["filas"]]
                getattr(self, tipo)[grupo["banco"], date.fromisoformat(grupo["fecha"])] = filas
        self.estados += datos["estados"]

    def recordar(self, tipo, banco, fecha, filas):
        getattr(self, tipo)[banco, fecha] = filas
        self.hoy[tipo].append({"banco": banco, "fecha": str(fecha), "filas": filas})

    def ultima_posicion(self, banco, antes_de):
        fechas = [f for b, f in self.posiciones if b == banco and f < antes_de]
        if not fechas:
            return None, None
        return max(fechas), self.posiciones[banco, max(fechas)]

    def pendientes(self, estados_hoy):
        """Lo que quedó sin resolver en días anteriores."""
        clave = lambda e: (e["fecha"], e["banco"], e["tipo"])
        resueltos = {clave(e) for e in self.estados + estados_hoy if e["estado"] == "recibido"}
        repetidos = {clave(e) for e in estados_hoy}
        return [e for e in self.estados if e["estado"] in ("falta", "revisar")
                and clave(e) not in resueltos | repetidos]

    def guardar(self, estados):
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        datos = dict(self.hoy, estados=estados)
        self.ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
