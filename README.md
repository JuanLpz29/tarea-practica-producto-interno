# ¿Llegaron bien los archivos?

Revisa los archivos que mandan los bancos cada día, decide en cuáles se puede confiar y le dice a back office qué hacer.

## Cómo se ejecuta

Requiere Python 3.9 o superior. No hay nada que instalar.

```
python3 procesar.py dias/2026-11-09     # un día
python3 procesar_todos.py               # todas las carpetas de dias/, en orden
python3 -m unittest discover tests      # pruebas
```

Los resultados quedan en `salida/`: `estado_AAAA-MM-DD.csv`, `posiciones_AAAA-MM-DD.csv` y `vista_AAAA-MM-DD.html`, que se abre en el navegador.

Para un día nuevo, deja su carpeta en `dias/` y procésala. Los días van en orden, porque cada uno se compara con los anteriores.

## Cómo está armado

| Archivo | Qué hace |
|---|---|
| `procesar.py` | Sigue el recorrido completo de un día |
| `procesar_todos.py` | Repite lo anterior para cada carpeta de `dias/`, en orden |
| `lectores.py` | Un lector por banco. Si el formato no es el conocido, no adivina |
| `reglas.py` | Decide si las posiciones son confiables |
| `memoria.py` | Guarda lo de cada día en `salida/memoria/` y lee solo los anteriores |
| `vista.py` | Genera la página de back office |
| `feriados.csv` | Feriados por país |

## Cómo decide

1. El archivo debe pesar lo que dice `recepcion.csv`, tener el formato conocido y traer la fecha de su nombre.
2. Las cantidades deben cuadrar: **última posición confiable + compras − ventas = posición de hoy**.
3. Los precios no pueden cambiar más de 25% contra la última posición confiable, repetirse todos, ni alejarse más de 10% del precio de una compra o venta.
4. Si algo falla, el archivo completo queda en `revisar` y sus posiciones no se publican.
5. Si llegan varias versiones, se usa la última recibida, solo si pasa los controles.

## Supuestos

- El 9 de noviembre de 2026 es el único día que se acepta sin comparar. Cualquier otro sin historia queda en `revisar`.
- Las horas límite están en hora de Chile, igual que `recepcion.csv`.
- `feriados.csv` cubre desde el 9 de noviembre de 2026 hasta el 1 de enero de 2027 y hay que actualizarlo. Fuentes: [Reserva Federal](https://federalreserve.gov/aboutthefed/k8.htm) para Estados Unidos; [CNN Chile](https://www.cnnchile.com/servicios/que-feriados-hay-en-2026-y-cuales-son-irrenunciables/) y [Canal 13](https://www.13.cl/programas/noticias-13/servicios/habra-feriado-bancario-este-2026-asi-funcionaran-los-bancos-el) para Chile.

## Límites conocidos

- Back office no puede aprobar un archivo en `revisar` desde el programa: hay que recibir uno corregido.
- Si llega una corrección de un día anterior, los días posteriores no se recalculan solos.
- Los límites de 25% y 10% son un criterio inicial, no salen de datos históricos.

## Cómo usé la IA

Usé Claude (Claude Code) para escribir el código y las pruebas, y para discutir los casos dudosos. Las decisiones son mías. `decisiones.md` se redactó con ayuda de IA a partir de ellas.

También revisé como referencia la solución de un amigo. De ahí tomé el enfoque general de cuadrar posiciones con movimientos y guardar memoria por día; este código se escribió desde cero.

**Un momento en que corregí lo que propuso: separar los comandos.** La IA puso el proceso de un día y el de todos en `procesar.py`, y se elegía con un argumento:

```python
opciones.add_argument("--todos", action="store_true", help="procesa todas las carpetas de dias/, en orden")
```

Después de ver cómo lo organizaba mi amigo, pedí "procesar todos separado de procesar", porque prefiero tener cada cosa en su archivo. Ahora `procesar.py` hace un día y `procesar_todos.py` los recorre en orden.

## Tiempo y qué haría con más

Le dediqué al menos 4 horas, incluido el estudio del enunciado y de los datos.

Con más tiempo armaría una API con un entorno de pruebas, donde se puedan ejecutar distintas versiones del programa con los mismos archivos y comparar sus resultados antes de publicar. Eso ayudaría a evitar el problema de la pregunta "Cambios" de `decisiones.md`. Después haría la API de producción, para que otros sistemas consulten el estado de cada banco y las posiciones confiables.
