import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk, messagebox
from sqlalchemy.exc import SQLAlchemyError
import operaciones as op
from graficos import mostrar_graficos

TIPOS = ["Fútbol", "Ciclismo", "Acuático", "General"]
COLUMNAS_ARRIENDOS = ("id", "equipo", "cliente", "inicio", "fin", "cantidad", "estado")


def crear_tabla(padre, columnas):
    tabla = ttk.Treeview(padre, columns=columnas, show="headings", selectmode="browse")
    for columna in columnas:
        tabla.heading(columna, text=columna.capitalize())
        tabla.column(columna, width=100, anchor="center")
    tabla.pack(fill="both", expand=True, padx=20, pady=10)
    return tabla


def llenar(tabla, filas):
    tabla.delete(*tabla.get_children())
    for fila in filas:
        tabla.insert("", tk.END, values=fila)


def seleccionado(tabla):
    seleccion = tabla.selection()
    return tabla.item(seleccion[0], "values") if seleccion else None


def id_de(tabla, mensaje):
    fila = seleccionado(tabla)
    if not fila:
        raise ValueError(mensaje)
    return int(fila[0])


def campo(padre, texto, fila, columna, valores=None):
    variable = tk.StringVar()
    ttk.Label(padre, text=texto).grid(row=fila, column=columna * 2, padx=8, pady=4, sticky="w")
    if valores is None:
        widget = ttk.Entry(padre, textvariable=variable, width=25)
    else:
        widget = ttk.Combobox(padre, textvariable=variable, values=valores, state="readonly", width=23)
    widget.grid(row=fila, column=columna * 2 + 1, padx=8, pady=4, sticky="w")
    return variable, widget


def poner_botones(padre, fila, acciones):
    marco = ttk.Frame(padre)
    marco.grid(row=fila, column=2, columnspan=2, padx=8, pady=4, sticky="w")
    for texto, comando in acciones:
        ttk.Button(marco, text=texto, command=comando).pack(side="left", padx=4)


def numero(texto, nombre):
    try:
        return int(texto.strip())
    except ValueError:
        raise ValueError(f"{nombre} debe ser un número entero.")


def fecha(texto):
    try:
        return date.fromisoformat(texto.strip())
    except ValueError:
        raise ValueError("La fecha debe tener formato AAAA-MM-DD.")


def ejecutar(accion, *despues):
    try:
        accion()
    except ValueError as error:
        messagebox.showwarning("Aviso", str(error))
    except SQLAlchemyError:
        messagebox.showerror("Error", "Ocurrió un error en la base de datos.")
    else:
        for paso in despues:
            paso()


def crear_pestana_equipos(pestanas):
    marco = ttk.Frame(pestanas)
    pestanas.add(marco, text="Equipos")
    form = ttk.LabelFrame(marco, text="Datos del equipo")
    form.pack(fill="x", padx=20, pady=10)

    tipo, _ = campo(form, "Tipo:", 0, 0, TIPOS)
    nombre, _ = campo(form, "Nombre:", 0, 1)
    categoria, combo_categoria = campo(form, "Categoría:", 1, 0, [])
    precio, _ = campo(form, "Precio diario:", 1, 1)
    stock, _ = campo(form, "Stock total:", 2, 0)
    tipo.set(TIPOS[0])

    tabla = crear_tabla(marco, ("id", "nombre", "categoria", "precio", "total", "disponible"))
    seleccione = "Selecciona un equipo de la tabla."

    def refrescar():
        combo_categoria["values"] = [f"{c['id']} - {c['nombre']}" for c in op.listar_categorias()]
        llenar(tabla, [(e["id"], e["nombre"], e["categoria"], e["precio_diario"],
                        e["stock_total"], e["stock_disponible"]) for e in op.listar_equipos()])

    def limpiar():
        for variable in (nombre, categoria, precio, stock):
            variable.set("")
        tipo.set(TIPOS[0])
        tabla.selection_remove(*tabla.selection())

    def elegir(evento):
        fila = seleccionado(tabla)
        if fila:
            nombre.set(fila[1])
            precio.set(fila[3])
            stock.set(fila[4])
            categoria.set("")
            for opcion in combo_categoria["values"]:
                if opcion.endswith(" - " + str(fila[2])):
                    categoria.set(opcion)

    def datos():
        if not categoria.get():
            raise ValueError("Selecciona una categoría.")
        return (nombre.get(), int(categoria.get().split(" - ")[0]),
                numero(precio.get(), "El precio diario"), numero(stock.get(), "El stock total"))

    def guardar():
        ejecutar(lambda: op.crear_equipo(tipo.get(), *datos()), limpiar, refrescar)

    def actualizar():
        ejecutar(lambda: op.actualizar_equipo(id_de(tabla, seleccione), *datos()), limpiar, refrescar)

    def eliminar():
        ejecutar(lambda: op.eliminar_equipo(id_de(tabla, seleccione)), limpiar, refrescar)

    poner_botones(form, 2, [("Guardar", guardar), ("Actualizar", actualizar),
                            ("Eliminar", eliminar), ("Limpiar", limpiar)])
    tabla.bind("<<TreeviewSelect>>", elegir)
    return refrescar


def crear_pestana_clientes(pestanas):
    marco = ttk.Frame(pestanas)
    pestanas.add(marco, text="Clientes")
    form = ttk.LabelFrame(marco, text="Datos del cliente")
    form.pack(fill="x", padx=20, pady=10)

    nombre, _ = campo(form, "Nombre:", 0, 0)
    correo, _ = campo(form, "Correo:", 0, 1)
    telefono, _ = campo(form, "Teléfono:", 1, 0)

    tabla = crear_tabla(marco, ("id", "nombre", "correo", "telefono"))
    seleccione = "Selecciona un cliente de la tabla."

    def refrescar():
        llenar(tabla, [(c["id"], c["nombre"], c["correo"], c["telefono"]) for c in op.listar_clientes()])

    def limpiar():
        for variable in (nombre, correo, telefono):
            variable.set("")
        tabla.selection_remove(*tabla.selection())

    def elegir(evento):
        fila = seleccionado(tabla)
        if fila:
            nombre.set(fila[1])
            correo.set(fila[2])
            telefono.set(fila[3])

    def guardar():
        ejecutar(lambda: op.crear_cliente(nombre.get(), correo.get(), telefono.get()), limpiar, refrescar)

    def actualizar():
        ejecutar(lambda: op.actualizar_cliente(id_de(tabla, seleccione), nombre.get(),
                                               correo.get(), telefono.get()), limpiar, refrescar)

    def eliminar():
        ejecutar(lambda: op.eliminar_cliente(id_de(tabla, seleccione)), limpiar, refrescar)

    poner_botones(form, 1, [("Guardar", guardar), ("Actualizar", actualizar),
                            ("Eliminar", eliminar), ("Limpiar", limpiar)])
    tabla.bind("<<TreeviewSelect>>", elegir)
    return refrescar


def crear_pestana_arriendos(pestanas):
    marco = ttk.Frame(pestanas)
    pestanas.add(marco, text="Arriendos")
    form = ttk.LabelFrame(marco, text="Nuevo arriendo")
    form.pack(fill="x", padx=20, pady=10)

    equipo, combo_equipo = campo(form, "Equipo:", 0, 0, [])
    cliente, combo_cliente = campo(form, "Cliente:", 0, 1, [])
    cantidad, _ = campo(form, "Cantidad:", 1, 0)
    inicio, _ = campo(form, "Inicio (AAAA-MM-DD):", 1, 1)
    fin, _ = campo(form, "Fin previsto:", 2, 0)
    inicio.set(date.today().isoformat())
    fin.set((date.today() + timedelta(days=7)).isoformat())

    consultas = ttk.Notebook(marco)
    consultas.pack(fill="both", expand=True, padx=20, pady=10)

    def sub_tabla(titulo, columnas):
        sub = ttk.Frame(consultas)
        consultas.add(sub, text=titulo)
        return crear_tabla(sub, columnas)

    activos = sub_tabla("Arriendos activos", COLUMNAS_ARRIENDOS)
    historial = sub_tabla("Historial", COLUMNAS_ARRIENDOS)
    disponibles = sub_tabla("Equipos disponibles", ("id", "nombre", "categoria", "precio", "disponible"))

    def fila(a):
        return (a["id"], a["equipo"], a["cliente"], str(a["fecha_inicio"]),
                str(a["fecha_fin_prevista"]), a["cantidad"], a["estado"])

    def refrescar():
        libres = op.listar_equipos_disponibles()
        combo_equipo["values"] = [f"{e['id']} - {e['nombre']} (disp. {e['stock_disponible']})" for e in libres]
        combo_cliente["values"] = [f"{c['id']} - {c['nombre']}" for c in op.listar_clientes()]
        llenar(disponibles, [(e["id"], e["nombre"], e["categoria"], e["precio_diario"],
                              e["stock_disponible"]) for e in libres])
        llenar(activos, [fila(a) for a in op.listar_arriendos_activos()])
        llenar(historial, [fila(a) for a in op.listar_historial()])

    def limpiar():
        for variable in (equipo, cliente, cantidad):
            variable.set("")

    def registrar():
        if not equipo.get() or not cliente.get():
            return messagebox.showwarning("Aviso", "Selecciona un equipo y un cliente.")
        ejecutar(lambda: op.registrar_arriendo(
            int(equipo.get().split(" - ")[0]), int(cliente.get().split(" - ")[0]),
            numero(cantidad.get(), "La cantidad"), fecha(fin.get()), fecha(inicio.get())),
            limpiar, refrescar)

    def devolver():
        mensaje = "Selecciona un arriendo en 'Arriendos activos'."
        ejecutar(lambda: op.devolver_arriendo(id_de(activos, mensaje)), refrescar)

    poner_botones(form, 2, [("Registrar arriendo", registrar), ("Devolver seleccionado", devolver)])
    return refrescar


def crear_pestana_graficos(pestanas):
    marco = ttk.Frame(pestanas)
    pestanas.add(marco, text="Gráficos")
    ttk.Button(marco, text="Mostrar gráficos", command=lambda: ejecutar(mostrar_graficos)).pack(pady=30)


def crear_pestanas_restantes(pestanas):
    refrescos = [
        crear_pestana_equipos(pestanas),
        crear_pestana_clientes(pestanas),
        crear_pestana_arriendos(pestanas),
    ]
    crear_pestana_graficos(pestanas)

    def refrescar_todo(evento=None):
        for refrescar in refrescos:
            refrescar()

    pestanas.bind("<<NotebookTabChanged>>", refrescar_todo)
    refrescar_todo()