"""Una ficha por banco: cómo viene escrito su archivo.

En `posiciones` y `movimientos`, a la izquierda va el nombre que usa el banco
y a la derecha el nuestro. None = la columna debe venir, pero no la usamos.
"""

FICHAS = {
    "alerce": {
        "formato": "csv",
        "separador": ";",
        "codificacion": "cp1252",
        "fecha": "%d/%m/%Y",
        "numero": "chileno",
        "posiciones": {"Fecha": "fecha", "Cuenta": "cuenta", "Nemotécnico": "instrumento",
                       "Cantidad": "cantidad", "Precio": "precio", "Moneda": "moneda"},
        "movimientos": {"Fecha": "fecha", "Cuenta": "cuenta", "Operación": "operacion", "Nemotécnico": "instrumento",
                        "Cantidad": "cantidad", "Precio": "precio", "Moneda": "moneda"},
    },
    "callecalle": {
        "formato": "csv",
        "separador": ",",
        "codificacion": "utf-8",
        "fecha": "%Y-%m-%d",
        "numero": "simple",
        "posiciones": {"fecha": "fecha", "cuenta": "cuenta", "instrumento": "instrumento", "mercado": None,
                       "cantidad": "cantidad", "precio": "precio", "moneda": "moneda"},
        "movimientos": {"fecha": "fecha", "cuenta": "cuenta", "operacion": "operacion", "instrumento": "instrumento",
                        "cantidad": "cantidad", "precio": "precio", "moneda": "moneda"},
    },
    "lingue": {
        "formato": "json",
        "fecha": "%Y-%m-%d",
        "campo_fecha": "asOf",
        "listas": {"posiciones": "positions", "movimientos": "transactions"},
        # DECISIÓN: el 12-11 mandó `units` en vez de `quantity`. No se acepta
        # hasta que el banco lo confirme: el archivo queda en revisar.
        "posiciones": {"account": "cuenta", "symbol": "instrumento", "quantity": "cantidad",
                       "price": "precio", "currency": "moneda"},
        "movimientos": {"account": "cuenta", "symbol": "instrumento", "side": "operacion", "quantity": "cantidad",
                        "price": "precio", "currency": "moneda"},
    },
}
