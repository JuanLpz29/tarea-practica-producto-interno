# ¿Llegaron bien los archivos?

**Fintree · Producto Interno · Tarea práctica**

Gracias por seguir en el proceso. Esta tarea se parece a un trabajo real del equipo. Los bancos, las cuentas y los datos son ficticios.

## Contexto

Cada día hábil, varios bancos nos envían archivos con las inversiones de los clientes. Antes de usarlos hay que saber si llegaron y si se puede confiar en ellos. El equipo de back office, que no es técnico, necesita ver cada mañana qué pasó con cada banco y qué tiene que hacer.

**Entregar un dato equivocado cuesta mucho más que entregarlo tarde.**

| Término | Qué significa |
|---|---|
| Posiciones | Cuánto tiene cada cuenta de cada instrumento al cierre del día |
| Movimientos | Las compras y ventas de ese día |
| Instrumento | Una acción o un fondo, por ejemplo `COPEC` o `AAPL` |

## Qué recibes

- `enunciado.pdf` y `enunciado.md`: este documento, en dos formatos. El contenido es el mismo.
- `archivos_esperados.csv`: qué archivos envía cada banco, con qué nombre y hasta qué hora.
- `dias/AAAA-MM-DD/`: una carpeta por día, del 9 al 13 de noviembre de 2026. Cada una trae `recepcion.csv` (qué llegó y a qué hora, en hora de Chile) y `archivos/` (tal como los envió el banco).
- `decisiones.md`: la plantilla para explicar tus decisiones.

Cada banco usa su propio formato, y descubrirlo es parte de la tarea. No modifiques los archivos a mano. El 9 de noviembre es el primer día: no hay datos anteriores.

## Qué tienes que construir

Un programa, en el lenguaje que prefieras, que reciba **la carpeta de un día** y produzca:

**1. `estado_AAAA-MM-DD.csv`**, con las columnas `fecha,banco,tipo,archivo,estado,motivo,accion`.

- Cada archivo esperado y cada archivo recibido aparece al menos una vez. Nada se pierde en silencio.
- `banco` y `tipo` se escriben como en `archivos_esperados.csv`.
- `fecha` es el día al que corresponde el dato.
- `archivo` es el nombre del archivo recibido. Si no llegó, déjalo vacío.
- `motivo` explica en una frase por qué quedó en ese estado, y `accion` dice qué tiene que hacer back office. Pueden ir vacíos si no hay nada que explicar o hacer.
- `estado` es uno de estos:

| Estado | Cuándo |
|---|---|
| `recibido` | Llegó y se puede usar |
| `falta` | Debía llegar y no llegó |
| `no_esperado` | No llegó, y no había que esperarlo |
| `reemplazado` | Llegó, pero se usa otro en su lugar |
| `revisar` | Llegó, pero una persona tiene que mirarlo antes de usarlo |

**2. `posiciones_AAAA-MM-DD.csv`**, con las posiciones en las que confías, de todos los bancos en un solo formato. Las posiciones que quedaron por revisar no van aquí. Columnas: `fecha,banco,cuenta,instrumento,cantidad,precio,moneda`. Fechas `AAAA-MM-DD`, punto decimal, sin separador de miles y en UTF-8.

**3. Una vista simple para back office**: una página que muestre cómo está cada banco y qué hay que hacer. Puede ser un HTML generado. Nos importa que se entienda, no el diseño.

Los dos CSV llevan en el nombre el día que procesas. Si ese día llega un dato de una fecha anterior, va en el mismo archivo, con su propia `fecha`.

Procesa los días en orden, como si llegaran de a uno. Tu programa puede recordar lo de días anteriores, pero no mirar los siguientes. Si se ejecuta dos veces seguidas el mismo día, el resultado debe ser el mismo.

**No hay una única respuesta correcta.** Nos interesa qué encuentras, qué decides y por qué. Una solución parcial bien explicada vale más que una completa sin explicación.

## Qué entregas

Un .zip o un repositorio, respondiendo el mismo correo en que recibiste la tarea, con:

1. **El código.** Otra persona debería poder entenderlo en 10 minutos y ejecutarlo desde cero siguiendo el README, con un comando que procese la carpeta de un día. Si además tienes uno que procese los cinco días, mejor.
2. **Los resultados** de los cinco días.
3. **`decisiones.md`.** Es la parte más importante. Explica las cinco situaciones que consideres más delicadas, no todas, y responde las preguntas del final.
4. **En el README, cómo usaste la IA:** qué herramientas y hasta tres momentos en que corregiste o descartaste algo que te propuso, con el extracto. Si no usaste IA, cuéntanos cómo comprobaste tu solución.
5. **Cuánto tiempo te tomó** y qué harías con más tiempo.

## Cómo evaluamos

| Criterio | Peso | Qué miramos |
|---|---|---|
| Decisiones y explicación | 30% | Si cada decisión tiene una razón y reconoces sus consecuencias |
| Código | 25% | Si corre desde cero, se entiende y serviría para el día siguiente |
| Uso de IA y verificación | 20% | Si aprovechas las herramientas y compruebas lo que producen |
| Comprensión del problema | 15% | Qué situaciones detectaste y si entendiste su efecto |
| Resultado | 10% | Si los archivos y la vista calzan con lo que explicas |

## Tiempo y herramientas

- Calculamos unas 3 horas. La fecha de entrega está en el correo.
- Puedes usar IA durante todo el trabajo.
- Si se te acaba el tiempo, entrega lo que tengas y explica qué falta.
- Usaremos tu entrega solo para evaluarte en este proceso.

## Qué sigue

Si pasas a la siguiente etapa, tendremos una reunión técnica de una hora. Nos mostrarás tu solución y la ejecutaremos con los archivos de un día nuevo, así que tenla lista en tu computador. También haremos juntos un cambio pequeño a tu código, con las herramientas que uses siempre, IA incluida. No importa si no alcanzas a terminarlo: queremos ver cómo lo piensas.

## Si tienes dudas

El enunciado y los archivos traen todo lo que necesitas. Si algo te parece ambiguo o contradictorio, elige la interpretación más razonable, anótala en `decisiones.md` y sigue adelante: no te descontaremos por eso. Es posible que no podamos responder consultas durante la prueba, así que no te detengas a esperar una respuesta.
