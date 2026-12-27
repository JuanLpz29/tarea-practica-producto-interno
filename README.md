# Control de Calidad de los datos que envía el banco.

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

Los dos comandos están en la raíz y la lógica en tres carpetas:

```
procesar.py             un día
procesar_todos.py       todos los días, en orden
lectores/               entiende el formato de cada banco
    fichas.py           cómo escribe cada banco: separador, fechas, números y columnas
    lectura.py          lee CSV y JSON según la ficha
control/                decide qué se puede usar
    dia.py              recorrido completo de un día: empezar a leer por aquí
    reglas.py           cuadre de cantidades y control de precios
    memoria.py          lo que se recuerda entre días, en salida/memoria/
    tablas.py           leer y escribir CSV
vista/                  página de back office
    pagina.py
    estilo.css
tests/                  escenarios completos
archivos_esperados.csv  qué manda cada banco y hasta qué hora
feriados.csv            feriados por país
```

Para agregar un banco que mande CSV o JSON no hay que escribir otro lector:

1. Agregar su ficha en `lectores/fichas.py`.
2. Agregar sus archivos en `archivos_esperados.csv`, con el mismo nombre de banco.
3. Si es de otro país, agregar sus feriados en `feriados.csv`.

Todavía falta resolver su primer día: como no tiene historia, sus posiciones quedan en `revisar` (ver "Límites conocidos").

## Cómo decide

1. El archivo debe pesar lo que dice `recepcion.csv`, tener el formato conocido y traer la fecha de su nombre.
2. Las cantidades deben cuadrar: **última posición confiable + compras − ventas = posición de hoy**.
3. Los precios no pueden cambiar más de 25% contra la última posición confiable, repetirse todos, ni alejarse más de 10% del precio de una compra o venta.
4. Si algo falla, el archivo completo queda en `revisar` y sus posiciones no se publican.
5. Si llegan varias versiones, se usa la última recibida, solo si pasa los controles.

Los supuestos detrás de estas reglas están en [`decisiones.md`](decisiones.md#mis-supuestos).

## Feriados

`feriados.csv` cubre desde el 9 de noviembre de 2026 hasta el 1 de enero de 2027 y hay que actualizarlo. Fuentes: [Reserva Federal](https://federalreserve.gov/aboutthefed/k8.htm) para Estados Unidos; [CNN Chile](https://www.cnnchile.com/servicios/que-feriados-hay-en-2026-y-cuales-son-irrenunciables/) y [Canal 13](https://www.13.cl/programas/noticias-13/servicios/habra-feriado-bancario-este-2026-asi-funcionaran-los-bancos-el) para Chile.

## Límites conocidos

- Si un archivo queda en `revisar`, back office no tiene un botón para aceptarlo. Sus posiciones se publican solo cuando el banco manda otro archivo que pase los controles.
- Un banco nuevo no tiene historia, así que sus posiciones quedarían en `revisar`: falta una forma de aceptar su primer día.
- Si llega una corrección de un día anterior, los días posteriores no se recalculan solos.

## Cómo usé la IA

Usé Claude, con su herramienta de proyectos (para trabajar con hilos), para escribir el código y las pruebas, y para discutir los casos dudosos. Las decisiones son mías. `decisiones.md` se redactó con ayuda de IA a partir de ellas.

Tres momentos en que corregí o cuestioné lo que propuso:

**1. Separar los comandos.** La IA puso el proceso de un día y el de todos en `procesar.py`, y se elegía con un argumento:

```python
opciones.add_argument("--todos", action="store_true", help="procesa todas las carpetas de dias/, en orden")
```

Pedí "procesar todos separado de procesar", porque prefiero tener cada cosa en su archivo. Ahora `procesar.py` hace un día y `procesar_todos.py` los recorre en orden.

**2. Ordenar el código en carpetas.** La IA dejó todos los módulos sueltos en la raíz:

```
lectores.py  memoria.py  procesar.py  procesar_todos.py  reglas.py  vista.py
```

Le pedí: "necesito modularizar esto por favor armemos carpetas para que tenga un ORDEN". Ahora la raíz solo tiene los dos comandos, y cada carpeta tiene una responsabilidad.

**3. No crear un archivo por banco.** Al ordenar las carpetas, la IA hizo un lector para cada banco:

```python
LECTORES = {"alerce": leer_alerce, "callecalle": leer_callecalle, "lingue": leer_lingue}
```

Lo cuestioné: "hay que hacer un .py nuevo por cada banco que agreguemos?". La IA propuso entonces una ficha de datos por banco y dos lectores comunes, y elegí esa opción porque repite menos código y crece mejor. Los resultados de los cinco días no cambiaron.

## Tiempo y qué haría con más

Le dediqué al menos 4 horas, incluido el estudio del enunciado y de los datos.

Con más tiempo armaría una API con un entorno de pruebas, donde se puedan ejecutar distintas versiones del programa con los mismos archivos y comparar sus resultados antes de publicar. Eso ayudaría a evitar el problema de la pregunta "Cambios" de `decisiones.md`. Después haría la API de producción, para que otros sistemas consulten el estado de cada banco y las posiciones confiables.
