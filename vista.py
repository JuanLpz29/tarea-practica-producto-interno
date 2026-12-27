"""Página para back office: cómo está cada banco y qué hay que hacer."""
from datetime import date
from html import escape

NOMBRES = {
    "recibido": "Se puede usar",
    "falta": "No llegó",
    "no_esperado": "No se esperaba",
    "reemplazado": "Se usa otra versión",
    "revisar": "No usar todavía",
}
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

ESTILO = """
body { font: 16px/1.5 system-ui, sans-serif; color: #1d2733; background: #f5f6f8; margin: 0; }
main { max-width: 960px; margin: auto; padding: 24px 16px 48px; }
h1 { margin: 0; font-size: 26px; } h2 { font-size: 19px; margin: 32px 0 10px; } h3 { margin: 0; font-size: 18px; }
p { margin: 4px 0; } .suave { color: #566373; }
.bancos { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin-top: 20px; }
.banco, .tarea, .caja { background: #fff; border: 1px solid #d8dde3; border-radius: 8px; padding: 14px 16px; }
.banco { border-top-width: 5px; } .banco.bien { border-top-color: #23794a; }
.banco.mal { border-top-color: #b3341f; } .banco.quieto { border-top-color: #7b8794; }
.resumen { font-weight: 600; margin-bottom: 8px; }
.bien .resumen { color: #1c6b40; } .mal .resumen { color: #a42d19; }
.tarea { margin-bottom: 10px; } .tarea .accion { font-weight: 600; }
.caja { overflow-x: auto; padding: 0; } table { border-collapse: collapse; width: 100%; font-size: 14px; }
th, td { text-align: left; vertical-align: top; padding: 9px 12px; border-bottom: 1px solid #e6e9ed; }
tr:last-child td { border-bottom: 0; } td.archivo { overflow-wrap: anywhere; min-width: 150px; }
"""


def escribir_vista(salida, dia, esperados, estados, posiciones, pendientes):
    problemas = [e for e in estados if e["estado"] in ("falta", "revisar")]
    bancos = list(dict.fromkeys(e["banco"] for e in esperados))
    tarjetas = "".join(tarjeta(b, dia, estados, posiciones, pendientes) for b in bancos)
    html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Archivos de bancos, {dia:%d-%m-%Y}</title><style>{ESTILO}</style></head><body><main>
<h1>Archivos de bancos</h1><p class="suave">{DIAS[dia.weekday()].capitalize()} {dia:%d-%m-%Y}</p>
<section class="bancos">{tarjetas}</section>
<h2>Qué hacer hoy</h2>{tareas(problemas) or '<p>Nada pendiente con los archivos de hoy.</p>'}
{'<h2>Sigue pendiente de días anteriores</h2>' + tareas(pendientes) if pendientes else ''}
<h2>Detalle de los archivos</h2><div class="caja">{tabla(estados)}</div>
</main></body></html>
"""
    (salida / f"vista_{dia}.html").write_text(html, encoding="utf-8")


def tarjeta(banco, dia, estados, posiciones, pendientes):
    propios = [e for e in estados if e["banco"] == banco and e["fecha"] == str(dia)]
    lineas = ""
    for tipo in ("posiciones", "movimientos"):
        del_tipo = {e["estado"] for e in propios if e["tipo"] == tipo}
        # Con varias versiones manda la que se usa; si ninguna se usa, el problema.
        estado = next(e for e in ("recibido", "revisar", "falta", "no_esperado", "reemplazado") if e in del_tipo)
        lineas += f"<p>{tipo.capitalize()}: {NOMBRES[estado].lower()}</p>"

    problemas = [e for e in estados if e["banco"] == banco and e["estado"] in ("falta", "revisar")]
    if problemas:
        clase, resumen = "mal", "Hay algo que resolver"
    elif all(e["estado"] == "no_esperado" for e in propios):
        clase, resumen = "quieto", "Hoy no envía archivos"
    else:
        clase, resumen = "bien", "Todo listo para usar"
    cantidad = sum(p["banco"] == banco for p in posiciones)
    atrasados = sum(e["banco"] == banco for e in pendientes)
    extra = f"<p>Pendientes anteriores: {atrasados}</p>" if atrasados else ""
    return (f'<article class="banco {clase}"><h3>{escape(banco.capitalize())}</h3><p class="resumen">{resumen}</p>'
            f'{lineas}<p class="suave">Posiciones entregadas: {cantidad}</p>{extra}</article>')


def tareas(filas):
    return "".join(
        f'<div class="tarea"><p class="accion">{escape(titulo(e))}: {escape(e["accion"])}</p>'
        f'<p>{escape(e["motivo"])}</p><p class="suave">{escape(e["archivo"])}</p></div>' for e in filas)


def titulo(e):
    if not e["banco"]:
        return "Archivo desconocido"
    return f"{e['banco'].capitalize()}, {e['tipo']} del {date.fromisoformat(e['fecha']):%d-%m}"


def tabla(estados):
    cuerpo = ""
    for e in estados:
        # El motivo de lo que hay que resolver ya está arriba, en "Qué hacer hoy".
        nota = "Ver arriba, en Qué hacer hoy." if e["estado"] in ("falta", "revisar") else e["motivo"]
        cuerpo += (f'<tr><td>{escape(titulo(e))}</td><td>{NOMBRES[e["estado"]]}</td>'
                   f'<td class="archivo">{escape(e["archivo"]) or "Sin archivo"}</td><td>{escape(nota)}</td></tr>')
    return ("<table><thead><tr><th>Qué es</th><th>Estado</th><th>Archivo</th><th>Nota</th></tr></thead>"
            f"<tbody>{cuerpo}</tbody></table>")
