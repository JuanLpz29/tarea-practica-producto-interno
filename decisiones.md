# Decisiones

## Mis supuestos

- **Feriados:** un banco no envía archivos en los feriados bancarios de su país. La duda está más abajo, en el caso de Lingue.
- **Atrasos:** un archivo que llega tarde sirve igual si pasa los controles. Queda en `recibido` y el motivo menciona el atraso.
- **Horas:** el enunciado solo dice que la hora de recepción es de Chile. Supongo que las horas límite también lo son, incluso para Lingue.
- **Primer día:** el 9 de noviembre no hay con qué comparar, así que acepto las posiciones si el archivo está completo y bien escrito. Cualquier otro día sin historia queda en `revisar`.
- **Cantidades:** solo cambian por compras y ventas. En la realidad también podría haber traspasos o divisiones de acciones, y el programa los dejaría en `revisar`.
- **Precios:** mando a `revisar` un cambio de más de 25% desde la última posición confiable, o una compra o venta con más de 10% de diferencia con el precio de la posición. El 25% queda muy por encima de los cambios de estos cinco días, que no pasaron de 3%, y muy por debajo de un error de decimales, que multiplica o divide el precio por 10. Son límites iniciales: confirmaría con back office si les acomodan o prefieren ajustarlos.
- **"Al cierre del día":** el enunciado define así las posiciones, pero los archivos llegan la mañana de ese mismo día. Uso la fecha que trae cada archivo y le preguntaría a los bancos a qué cierre corresponde.

## Las cinco situaciones más delicadas

### Lingue no envía nada en un feriado (11 de noviembre, posiciones y movimientos)

- **Evidencia:** ese día no llegó ningún archivo de Lingue. Es un banco de Estados Unidos (`US`) y el 11 de noviembre es Veterans Day, feriado bancario en ese país.
- **Opciones:** `falta`, para que back office lo reclame, o `no_esperado`.
- **Elección:** `no_esperado` en los dos archivos. Supongo que el banco no envía información en sus feriados. Un día hábil normal sin archivos sería `falta`.
- **Consecuencia:** back office ve que Lingue no envía archivos ese día y no tiene que hacer nada. No publico posiciones de Lingue ni repito las del día 10. Si mi supuesto está mal, nadie reclamaría un archivo que sí debía llegar.
- **Qué falta saber:** la bolsa de Estados Unidos sí abre ese día (no está entre los [feriados de la NYSE](https://www.nyse.com/trade/hours-calendars)), así que pudo haber operaciones. Le preguntaría a Lingue si envía archivos en los feriados bancarios.

### Lingue cambia `quantity` por `units` (12 de noviembre, `lingue-positions-2026-11-12.json`)

- **Evidencia:** el campo de la cantidad cambió de nombre sin aviso. Los números cuadran con el día 10: SPY tenía 30, se vendieron 6 y quedan 24. Las otras cinco cantidades no cambiaron.
- **Opciones:** leer `units` como si fuera `quantity` y publicar con una nota, o esperar la confirmación del banco.
- **Elección:** `revisar`. Es probable que signifiquen lo mismo, pero prefiero que el programa no adivine formatos.
- **Consecuencia:** back office le pide al banco que confirme el cambio. El costo es que seis posiciones, que probablemente están bien, salen tarde.
- **Si quedó por revisar:** le preguntaría a Lingue si `units` es la misma cantidad y si el cambio es permanente. Si lo confirma, se cambia el nombre en la ficha del banco.

### Una fila incompleta en Callecalle (13 de noviembre, `CC_posiciones_13-11-2026.csv`)

- **Evidencia:** la línea 5, CFISELVA de la cuenta CC-455, trae 6 datos en vez de 7. Falta `mercado` y los valores siguientes quedaron corridos: 310.25 aparece donde va el mercado.
- **Opciones:** corregir la fila a mano, publicar las otras cinco o retener el archivo completo.
- **Elección:** retener el archivo completo en `revisar`. Prefiero atrasarme antes que enviar algo posiblemente erróneo.
- **Consecuencia:** ese día no se publica ninguna posición de Callecalle, aunque cinco filas parecían buenas. Si publicara solo esas cinco, la cuenta CC-455 aparecería sin CFISELVA y alguien podría creer que ya no lo tiene.
- **Si quedó por revisar:** le pediría a Callecalle el archivo corregido y le preguntaría si el error afectó algo más que esa fila.

### Movimientos vacíos, pero posiciones completas (10 de noviembre, `CC_movimientos_10-11-2026.csv`)

- **Evidencia:** el archivo de movimientos pesa 0 bytes, ni siquiera trae los títulos de las columnas. Las posiciones sí llegaron: las seis cantidades son iguales a las del día 9 y los precios cambiaron, así que no parece una copia del día anterior.
- **Opciones:** retener también las posiciones, o publicarlas con una nota.
- **Elección:** los movimientos quedan en `revisar` y las posiciones en `recibido`, con una nota. Un archivo vacío no me dice que no hubo operaciones, solo que no tengo el dato.
- **Consecuencia:** back office puede usar las seis posiciones y le pide al banco los movimientos. Acepto un riesgo: si hubo una operación y las posiciones no alcanzaron a reflejarla, ese día no la detecto.
- **Si quedó por revisar:** le preguntaría a Callecalle si no hubo operaciones el 10 o si el archivo falló.

### Dos versiones del mismo archivo (11 de noviembre, `CC_posiciones_11-11-2026.csv` y su `_v2`)

- **Evidencia:** la cuenta CC-455 tenía 45.000 CHILE el día 10 y el 11 vendió 5.000, así que debía quedar con 40.000. La primera versión dice 45.000 y la segunda, 40.000. Es la única diferencia entre las dos.
- **Opciones:** usar la primera, que llegó a tiempo; usar la segunda, que llegó a las 09:41, después del límite de las 09:00; o dejar ambas en `revisar`.
- **Elección:** la segunda queda en `recibido` y la primera en `reemplazado`. La uso porque cuadra con la venta. Que sea la más nueva no basta.
- **Consecuencia:** back office usa los 40.000 correctos, 41 minutos después del límite, y ve por qué se descartó la otra versión. Si la segunda no hubiera cuadrado, ambas habrían quedado en `revisar` y no habría publicado nada de Callecalle.

## Si esto funcionara todos los días

**1. Avisos.** Una tarea independiente del programa revisaría, poco después de las 09:00 (la última hora límite), si ya está el `estado` de hoy. Si no está, le escribe al equipo técnico. Tiene que ser independiente porque un programa caído no puede avisar que se cayó. Back office recibiría un resumen diario con lo que está en `falta` o `revisar`, que es lo único que le exige hacer algo. Lo `recibido` y lo `no_esperado` se consultan en la página, sin aviso.

**2. Permisos.** Delegaría la aprobación en personas designadas de back office, y lo más importante sería la trazabilidad: quién aprobó, cuándo, qué archivo, por qué motivo estaba en `revisar` y qué respondió el banco. Si las cantidades no cuadran, como los 400 MSFT del día 13, pediría una segunda aprobación. Aprobar no permite cambiar los datos ni sirve para el archivo del día siguiente. Hoy el programa no tiene esta función.

**3. Cambios.** Lo primero es avisar a quienes usan los datos que no confíen en los de ese día. Después volvería a la versión que funcionaba y procesaría de nuevo desde el primer día afectado, en orden, porque cada día se compara con los anteriores. Con eso resuelto, compararía las salidas de ambas versiones para encontrar el error, y lo dejaría cubierto con una prueba antes de publicar otra vez.
