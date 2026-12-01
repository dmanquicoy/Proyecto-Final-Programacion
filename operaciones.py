from datetime import date
from sqlalchemy import func, desc
from sqlalchemy.exc import IntegrityError
from modelos import Session, Categoria, Equipo, Cliente, Arriendo
from factory import obtener_fabrica

def registrar_arriendo(equipo_id, cliente_id, cantidad, fecha_fin_prevista,
                       fecha_inicio=None):
    fecha_inicio = fecha_inicio or date.today()

    if cantidad is None or cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor a 0.")
    if fecha_fin_prevista < fecha_inicio:
        raise ValueError("La fecha de término no puede ser anterior a la de inicio.")

    with Session() as sesion:
        equipo = sesion.get(Equipo, equipo_id)
        if equipo is None:
            raise ValueError("El equipo no existe.")
        cliente = sesion.get(Cliente, cliente_id)
        if cliente is None:
            raise ValueError("El cliente no existe.")
        if cantidad > equipo.stock_disponible:
            raise ValueError(
                f"Stock insuficiente. Disponible: {equipo.stock_disponible}."
            )

        equipo.stock_disponible -= cantidad
        arriendo = Arriendo(
            equipo_id=equipo_id,
            cliente_id=cliente_id,
            fecha_inicio=fecha_inicio,
            fecha_fin_prevista=fecha_fin_prevista,
            cantidad=cantidad,
            estado="ACTIVO",
        )
        sesion.add(arriendo)
        sesion.commit()
        return arriendo.id

def devolver_arriendo(arriendo_id):
    with Session() as sesion:
        arriendo = sesion.get(Arriendo, arriendo_id)
        if arriendo is None:
            raise ValueError("El arriendo no existe.")
        if arriendo.estado != "ACTIVO":
            raise ValueError("Este arriendo ya fue devuelto.")

        arriendo.equipo.stock_disponible += arriendo.cantidad
        arriendo.estado = "DEVUELTO"
        sesion.commit()

def listar_equipos_disponibles():
    with Session() as sesion:
        filas = (
            sesion.query(Equipo, Categoria.nombre)
            .join(Categoria, Equipo.categoria_id == Categoria.id)
            .filter(Equipo.stock_disponible > 0)
            .order_by(Equipo.nombre)
            .all()
        )
        return [
            {
                "id": e.id,
                "nombre": e.nombre,
                "categoria": cat,
                "precio_diario": e.precio_diario,
                "stock_disponible": e.stock_disponible,
            }
            for e, cat in filas
        ]

def _arriendos(estado=None):
    with Session() as sesion:
        consulta = (
            sesion.query(Arriendo, Equipo.nombre, Cliente.nombre)
            .join(Equipo, Arriendo.equipo_id == Equipo.id)
            .join(Cliente, Arriendo.cliente_id == Cliente.id)
        )
        if estado:
            consulta = consulta.filter(Arriendo.estado == estado)
        filas = consulta.order_by(Arriendo.id.desc()).all()
        return [
            {
                "id": a.id,
                "equipo": equipo,
                "cliente": cliente,
                "fecha_inicio": a.fecha_inicio,
                "fecha_fin_prevista": a.fecha_fin_prevista,
                "cantidad": a.cantidad,
                "estado": a.estado,
            }
            for a, equipo, cliente in filas
        ]

def listar_arriendos_activos():
    return _arriendos("ACTIVO")

def listar_historial():
    return _arriendos()

def arriendos_por_categoria():
    with Session() as sesion:
        return (
            sesion.query(Categoria.nombre, func.count(Arriendo.id))
            .outerjoin(Equipo, Equipo.categoria_id == Categoria.id)
            .outerjoin(Arriendo, Arriendo.equipo_id == Equipo.id)
            .group_by(Categoria.id)
            .all()
        )

def equipos_mas_arrendados(limite=5):
    with Session() as sesion:
        total = func.count(Arriendo.id)
        return (
            sesion.query(Equipo.nombre, total)
            .join(Arriendo, Arriendo.equipo_id == Equipo.id)
            .group_by(Equipo.id)
            .order_by(desc(total))
            .limit(limite)
            .all()
        )

def listar_categorias():
    with Session() as sesion:
        categorias = sesion.query(Categoria).order_by(Categoria.id).all()
        return [
            {"id": c.id, "nombre": c.nombre, "descripcion": c.descripcion or ""}
            for c in categorias
        ]

def listar_equipos():
    with Session() as sesion:
        filas = (
            sesion.query(Equipo, Categoria.nombre)
            .join(Categoria, Equipo.categoria_id == Categoria.id)
            .order_by(Equipo.id)
            .all()
        )
        return [
            {
                "id": e.id,
                "nombre": e.nombre,
                "categoria_id": e.categoria_id,
                "categoria": cat,
                "precio_diario": e.precio_diario,
                "stock_total": e.stock_total,
                "stock_disponible": e.stock_disponible,
            }
            for e, cat in filas
        ]

def crear_equipo(tipo, nombre, categoria_id, precio_diario, stock_total):
    with Session() as sesion:
        if sesion.get(Categoria, categoria_id) is None:
            raise ValueError("La categoría no existe.")
        equipo = obtener_fabrica(tipo).crear_equipo(
            nombre, categoria_id, precio_diario, stock_total)
        sesion.add(equipo)
        sesion.commit()
        return equipo.id

def actualizar_equipo(equipo_id, nombre, categoria_id, precio_diario, stock_total):
    if not nombre.strip():
        raise ValueError("El nombre del equipo es obligatorio.")
    if precio_diario <= 0:
        raise ValueError("El precio diario debe ser mayor a 0.")
    if stock_total < 0:
        raise ValueError("El stock total no puede ser negativo.")

    with Session() as sesion:
        equipo = sesion.get(Equipo, equipo_id)
        if equipo is None:
            raise ValueError("El equipo no existe.")
        if sesion.get(Categoria, categoria_id) is None:
            raise ValueError("La categoría no existe.")

        diferencia = stock_total - equipo.stock_total
        nuevo_disponible = equipo.stock_disponible + diferencia
        if nuevo_disponible < 0:
            raise ValueError(
                "El stock total no puede quedar bajo las unidades arrendadas.")

        equipo.nombre = nombre.strip()
        equipo.categoria_id = categoria_id
        equipo.precio_diario = precio_diario
        equipo.stock_total = stock_total
        equipo.stock_disponible = nuevo_disponible
        sesion.commit()

def eliminar_equipo(equipo_id):
    with Session() as sesion:
        equipo = sesion.get(Equipo, equipo_id)
        if equipo is None:
            raise ValueError("El equipo no existe.")
        if equipo.arriendos:
            raise ValueError(
                "No se puede eliminar: el equipo tiene arriendos registrados.")
        sesion.delete(equipo)
        sesion.commit()

def listar_clientes():
    with Session() as sesion:
        clientes = sesion.query(Cliente).order_by(Cliente.id).all()
        return [
            {
                "id": c.id,
                "nombre": c.nombre,
                "correo": c.correo,
                "telefono": c.telefono or "",
            }
            for c in clientes
        ]

def _validar_cliente(nombre, correo):
    if not nombre.strip():
        raise ValueError("El nombre del cliente es obligatorio.")
    if "@" not in correo or "." not in correo:
        raise ValueError("Ingresa un correo válido.")

def crear_cliente(nombre, correo, telefono=""):
    _validar_cliente(nombre, correo)
    with Session() as sesion:
        cliente = Cliente(
            nombre=nombre.strip(),
            correo=correo.strip(),
            telefono=telefono.strip(),
        )
        sesion.add(cliente)
        try:
            sesion.commit()
        except IntegrityError:
            sesion.rollback()
            raise ValueError("Ya existe un cliente con ese correo.")
        return cliente.id

def actualizar_cliente(cliente_id, nombre, correo, telefono=""):
    _validar_cliente(nombre, correo)
    with Session() as sesion:
        cliente = sesion.get(Cliente, cliente_id)
        if cliente is None:
            raise ValueError("El cliente no existe.")
        cliente.nombre = nombre.strip()
        cliente.correo = correo.strip()
        cliente.telefono = telefono.strip()
        try:
            sesion.commit()
        except IntegrityError:
            sesion.rollback()
            raise ValueError("Ya existe un cliente con ese correo.")

def eliminar_cliente(cliente_id):
    with Session() as sesion:
        cliente = sesion.get(Cliente, cliente_id)
        if cliente is None:
            raise ValueError("El cliente no existe.")
        if cliente.arriendos:
            raise ValueError(
                "No se puede eliminar: el cliente tiene arriendos registrados.")
        sesion.delete(cliente)
        sesion.commit()