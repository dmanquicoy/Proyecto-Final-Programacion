import tkinter as tk
from tkinter import ttk, messagebox
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from modelos import Categoria, Equipo, Session, iniciar_bd
from vistas import crear_pestanas_restantes


def iniciar_interfaz():
    iniciar_bd()

    ventana = tk.Tk()
    ventana.title("Sistema de Arriendos")
    ventana.geometry("1000x700")

    pestanas = ttk.Notebook(ventana)
    pestanas.pack(fill="both", expand=True, padx=10, pady=10)

    categorias = ttk.Frame(pestanas)
    pestanas.add(categorias, text="Categorías")

    ttk.Label(
        categorias,
        text="Gestión de categorías").pack(pady=20)

    formulario = ttk.LabelFrame(
        categorias,
        text="Datos de la categoría")
    formulario.pack(fill="x", padx=20, pady=10)

    ttk.Label(formulario, text="Nombre:").grid(
        row=0, column=0, padx=10, pady=10, sticky="w")
    entrada_nombre = ttk.Entry(formulario, width=40)
    entrada_nombre.grid(
        row=0, column=1, padx=10, pady=10, sticky="w")

    ttk.Label(formulario, text="Descripción:").grid(
        row=1, column=0, padx=10, pady=10, sticky="w")
    entrada_descripcion = ttk.Entry(formulario, width=40)
    entrada_descripcion.grid(
        row=1, column=1, padx=10, pady=10, sticky="w")

    botones = ttk.Frame(formulario)
    botones.grid(
        row=2, column=1, padx=10, pady=10, sticky="w")

    listado = ttk.LabelFrame(
        categorias,
        text="Categorías registradas")
    listado.pack(fill="both", expand=True, padx=20, pady=10)

    tabla = ttk.Treeview(
        listado,
        columns=("id", "nombre", "descripcion"),
        show="headings",
        selectmode="browse")

    tabla.heading("id", text="ID")
    tabla.heading("nombre", text="Nombre")
    tabla.heading("descripcion", text="Descripción")

    tabla.column("id", width=60, stretch=False, anchor="center")
    tabla.column("nombre", width=200)
    tabla.column("descripcion", width=400)

    barra = ttk.Scrollbar(
        listado,
        orient="vertical",
        command=tabla.yview)
    tabla.configure(yscrollcommand=barra.set)

    barra.pack(side="right", fill="y")
    tabla.pack(side="left", fill="both", expand=True)

    categoria_seleccionada_id = None
    

    def limpiar_formulario():
        nonlocal categoria_seleccionada_id
        categoria_seleccionada_id = None

        entrada_nombre.delete(0, tk.END)
        entrada_descripcion.delete(0, tk.END)

        seleccion = tabla.selection()
        if seleccion:
            tabla.selection_remove(*seleccion)

        boton_guardar.state(["!disabled"])
        boton_actualizar.state(["disabled"])
        boton_eliminar.state(["disabled"])
        entrada_nombre.focus_set()

    def cargar_categorias():
        try:
            with Session() as sesion:
                consulta = select(Categoria).order_by(Categoria.id)
                registros = sesion.scalars(consulta).all()

                filas = [
                    (c.id, c.nombre, c.descripcion or "")
                    for c in registros]

        except SQLAlchemyError:
            messagebox.showerror(
                "Error",
                "No se pudieron cargar las categorías.")
            return

        for elemento in tabla.get_children():
            tabla.delete(elemento)

        for fila in filas:
            tabla.insert("", tk.END, values=fila)

    def seleccionar_categoria(event=None):
        nonlocal categoria_seleccionada_id

        seleccion = tabla.selection()
        if not seleccion:
            return

        valores = tabla.item(seleccion[0], "values")
        categoria_seleccionada_id = int(valores[0])

        entrada_nombre.delete(0, tk.END)
        entrada_nombre.insert(0, valores[1])

        entrada_descripcion.delete(0, tk.END)
        entrada_descripcion.insert(0, valores[2])

        boton_guardar.state(["disabled"])
        boton_actualizar.state(["!disabled"])
        boton_eliminar.state(["!disabled"])

    def guardar_categoria():
        nombre = entrada_nombre.get().strip()
        descripcion = entrada_descripcion.get().strip()

        if not nombre:
            messagebox.showwarning(
                "Datos inválidos",
                "Debes ingresar el nombre de la categoría.")
            return

        with Session() as sesion:
            try:
                nueva_categoria = Categoria(
                    nombre=nombre,
                    descripcion=descripcion)
                sesion.add(nueva_categoria)
                sesion.commit()

            except IntegrityError:
                sesion.rollback()
                messagebox.showerror(
                    "No se pudo guardar",
                    "Revisa los datos. Puede que ya exista "
                    "una categoría con ese nombre.")
                return

            except SQLAlchemyError:
                sesion.rollback()
                messagebox.showerror(
                    "Error",
                    "No se pudo guardar la categoría "
                    "en la base de datos.")
                return

        limpiar_formulario()
        cargar_categorias()

        messagebox.showinfo(
            "Categoría guardada",
            "La categoría se guardó correctamente.")

    def actualizar_categoria():
        if categoria_seleccionada_id is None:
            messagebox.showwarning(
                "Selecciona una categoría",
                "Primero selecciona una categoría de la tabla.")
            return

        nombre = entrada_nombre.get().strip()
        descripcion = entrada_descripcion.get().strip()

        if not nombre:
            messagebox.showwarning(
                "Datos inválidos",
                "Debes ingresar el nombre de la categoría.")
            return

        with Session() as sesion:
            try:
                categoria = sesion.get(
                    Categoria,
                    categoria_seleccionada_id)

                if categoria is None:
                    messagebox.showerror(
                        "Error",
                        "La categoría seleccionada ya no existe.")
                    return

                categoria.nombre = nombre
                categoria.descripcion = descripcion
                sesion.commit()

            except IntegrityError:
                sesion.rollback()
                messagebox.showerror(
                    "No se pudo actualizar",
                    "Revisa los datos. Puede que ya exista "
                    "una categoría con ese nombre.")
                return

            except SQLAlchemyError:
                sesion.rollback()
                messagebox.showerror(
                    "Error",
                    "No se pudo actualizar la categoría "
                    "en la base de datos.")
                return

        limpiar_formulario()
        cargar_categorias()

        messagebox.showinfo(
            "Categoría actualizada",
            "La categoría se actualizó correctamente.")

    def eliminar_categoria():
        if categoria_seleccionada_id is None:
            messagebox.showwarning(
                "Selecciona una categoría",
                "Primero selecciona una categoría de la tabla.")
            return

        with Session() as sesion:
            try:
                categoria = sesion.get(
                    Categoria,
                    categoria_seleccionada_id)

                if categoria is None:
                    messagebox.showerror(
                        "Error",
                        "La categoría seleccionada ya no existe.")
                    return

                consulta = select(Equipo.id).where(
                    Equipo.categoria_id == categoria.id
                ).limit(1)

                equipo_asociado = sesion.scalar(consulta)

                if equipo_asociado is not None:
                    messagebox.showwarning(
                        "No se puede eliminar",
                        "Esta categoría tiene equipos asociados. "
                        "No se eliminará.")
                    return

                confirmar = messagebox.askyesno(
                    "Confirmar eliminación",
                    f"¿Seguro que deseas eliminar la categoría "
                    f"'{categoria.nombre}'?\n\n"
                    "Esta acción no se puede deshacer.")

                if not confirmar:
                    return

                sesion.delete(categoria)
                sesion.commit()

            except IntegrityError:
                sesion.rollback()
                messagebox.showerror(
                    "No se pudo eliminar",
                    "La categoría tiene datos relacionados "
                    "que impiden eliminarla.")
                return

            except SQLAlchemyError:
                sesion.rollback()
                messagebox.showerror(
                    "Error",
                    "No se pudo eliminar la categoría "
                    "de la base de datos.")
                return

        limpiar_formulario()
        cargar_categorias()

        messagebox.showinfo(
            "Categoría eliminada",
            "La categoría se eliminó correctamente.")

    boton_guardar = ttk.Button(
        botones,
        text="Guardar categoría",
        command=guardar_categoria)
    boton_guardar.pack(side="left", padx=(0, 8))

    boton_actualizar = ttk.Button(
        botones,
        text="Actualizar categoría",
        command=actualizar_categoria,
        state="disabled")
    boton_actualizar.pack(side="left", padx=(0, 8))

    boton_eliminar = ttk.Button(
        botones,
        text="Eliminar categoría",
        command=eliminar_categoria,
        state="disabled")
    boton_eliminar.pack(side="left", padx=(0, 8))

    ttk.Button(
        botones,
        text="Limpiar",
        command=limpiar_formulario
    ).pack(side="left")

    tabla.bind("<<TreeviewSelect>>", seleccionar_categoria)

    cargar_categorias()
    crear_pestanas_restantes(pestanas)
    ventana.mainloop()


if __name__ == "__main__":
    iniciar_interfaz()

