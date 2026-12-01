# Sistema de Gestión de Arriendo de Equipamiento Deportivo

Proyecto Final – Evaluación 3 · Programación II · Universidad Católica de Temuco

Aplicación de escritorio para administrar categorías, equipos y clientes, registrar arriendos, controlar el stock y procesar devoluciones. Los datos se guardan en una base SQLite mediante SQLAlchemy ORM.

Integrantes: Diego Manquicoy y Benjamin Riquelme

## Tecnologías

- Python 3
- SQLAlchemy ORM
- SQLite
- Tkinter (interfaz)
- Matplotlib (gráficos)
- Factory Method (creación de equipos)

## Instalación y ejecución

1. Instalar Python 3 (Tkinter viene incluido; en Linux: `sudo apt install python3-tk`).
2. Instalar las dependencias:

```
pip install -r requirements.txt
```

3. Ejecutar la aplicación:

```
python main.py
```

La base de datos `arriendos.db` se crea automáticamente la primera vez que se ejecuta la aplicación. Los datos se conservan al cerrar y reabrir.

## Estructura del proyecto

| Archivo | Contenido |
|---|---|
| `main.py` | Punto de entrada de la aplicación |
| `modelos.py` | Modelos ORM y conexión a SQLite |
| `operaciones.py` | CRUD, arriendos, devoluciones y consultas |
| `factory.py` | Factory Method para crear equipos |
| `interfaz.py` | Ventana principal con Tkinter y pestaña de Categorías |
| `vistas.py` | Pestañas de Equipos, Clientes, Arriendos y Gráficos |
| `graficos.py` | Gráficos con Matplotlib |

## Modelo de datos

- **Categoria**: id, nombre (único), descripcion. Tiene muchos equipos.
- **Equipo**: id, nombre, categoria_id, precio_diario (> 0), stock_total (>= 0), stock_disponible (>= 0 y <= stock_total). Pertenece a una categoría y tiene arriendos.
- **Cliente**: id, nombre, correo (único), telefono. Tiene muchos arriendos.
- **Arriendo**: id, equipo_id, cliente_id, fecha_inicio, fecha_fin_prevista, cantidad (> 0), estado (ACTIVO o DEVUELTO). Pertenece a un equipo y a un cliente.

## Reglas de negocio implementadas

- No se permite stock negativo ni stock disponible mayor al total.
- Un arriendo solo se registra si el equipo y el cliente existen y la cantidad es positiva y no supera el stock disponible.
- El stock se descuenta en la misma transacción que registra el arriendo.
- La fecha de término prevista no puede ser anterior a la de inicio.
- Solo se pueden devolver arriendos ACTIVOS; la devolución restituye exactamente las unidades arrendadas y no se puede repetir.
- No se pueden eliminar categorías, equipos ni clientes que tengan registros relacionados; se informa al usuario.

## Factory Method

Cada tipo de equipamiento (Fútbol, Ciclismo, Acuático, General) tiene su propia fábrica con reglas propias, como el precio diario mínimo. Quien necesita crear un equipo pide la fábrica del tipo con `obtener_fabrica(tipo)` y llama a `crear_equipo(...)`. La fábrica valida los datos y devuelve un objeto `Equipo` (el mismo modelo ORM que se guarda en la base de datos) con `stock_disponible` igual a `stock_total`. Así, las reglas de cada tipo quedan separadas de la interfaz y de las operaciones, y agregar un tipo nuevo solo requiere crear otra subclase.

## Pruebas de demostración

| Paso | Acción | Resultado esperado |
|---|---|---|
| 1 | Crear categoría y equipo con stock total 5 | Stock disponible 5 |
| 2 | Crear cliente y registrar arriendo de 2 unidades | Stock disponible 3; arriendo ACTIVO |
| 3 | Intentar arrendar 4 unidades adicionales | Operación rechazada; stock sigue en 3 |
| 4 | Devolver arriendo de 2 unidades | Stock disponible 5; estado DEVUELTO |
| 5 | Intentar devolver el mismo arriendo | Operación rechazada; stock sigue en 5 |
| 6 | Cerrar y reabrir la aplicación; mostrar gráficos | Datos persistentes y gráficos basados en la BD |

## Capturas

Las imágenes están en la carpeta `capturas/`.

## Fuentes consultadas

- Tkinter: https://docs.python.org/3/library/tkinter.html
- Matplotlib: https://matplotlib.org/stable/users/index.html
- Factory Method: https://refactoring.guru/es/design-patterns/factory-method
- SQLAlchemy ORM: https://docs.sqlalchemy.org/en/20/orm/