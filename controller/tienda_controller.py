# controllers/tienda_controller.py

from flask import Blueprint, render_template, request
from flask_login import current_user
from sqlalchemy import text
from sqlalchemy.exc import ProgrammingError

from db_models import (
    db,
    Venta,
    DetalleVenta,
    Juego,
    Dlc,
    Producto,
    Desarrolladora,
    Distribuidora,
    Genero,
)
from viewmodels import ViewTienda
from controller.account_controller import get_productos_comprados_por_usuario

tienda_bp = Blueprint("tienda", __name__, url_prefix="/tienda")


@tienda_bp.route("/", methods=["GET"])
def index():
    # --- Parámetros de la query string ---
    search_string = request.args.get("SearchString", default="", type=str)
    sort_order = request.args.get("sortOrder", default="", type=str)
    filter_distribuidora = request.args.get("filterDistribuidora", default="", type=str)
    filter_desarrolladora = request.args.get("filterDesarrolladora", default="", type=str)
    page_number = request.args.get("pageNumber", default=1, type=int)

    page_size = 10
    if page_number < 1:
        page_number = 1

    # --- Usuario logueado (puede ser None) ---
    id_usuario = None
    if current_user.is_authenticated:
        id_usuario = current_user.id

    # --- Productos comprados por el usuario ---
    productos_comprados_ids = []
    if id_usuario is not None:
        productos_comprados_ids = get_productos_comprados_por_usuario(id_usuario)

    # --- 1. Consulta de JUEGOS BASE (IdCategoria == 1) ---
    juegos_rows = []
    try:
        juegos_query = (
            db.session.query(
                Producto.id.label("id_producto"),
                Producto.nombre.label("nombre"),
                Producto.precio.label("precio"),
                Desarrolladora.nombre.label("desarrolladora"),
                Distribuidora.nombre.label("distribuidora"),
                Genero.nombre.label("genero"),
                Producto.date_create.label("fecha_creacion"),
            )
            .join(Juego, Juego.id_producto == Producto.id)
            .join(Desarrolladora, Juego.id_desarrolladora == Desarrolladora.id)
            .join(Distribuidora, Juego.id_distribuidora == Distribuidora.id)
            .join(Genero, Juego.id_genero == Genero.id)
            .filter(Producto.id_categoria == 1)
        )

        if productos_comprados_ids:
            juegos_query = juegos_query.filter(~Producto.id.in_(productos_comprados_ids))

        juegos_rows = juegos_query.all()
    except (ProgrammingError, Exception) as e:
        # Fallback: raw SQL query para obtener juegos
        try:
            where_clause = f"WHERE p.id_categoria = 1"
            if productos_comprados_ids:
                ids_str = ",".join(str(id) for id in productos_comprados_ids)
                where_clause += f" AND p.id NOT IN ({ids_str})"
            
            sql = text(f"""
                SELECT 
                    p.id as id_producto,
                    p.nombre as nombre,
                    p.precio as precio,
                    des.nombre as desarrolladora,
                    dis.nombre as distribuidora,
                    g.nombre as genero,
                    p.DateCreate as fecha_creacion
                FROM producto p
                JOIN juego j ON j.id_producto = p.id
                JOIN desarrolladora des ON j.id_desarrolladora = des.id
                JOIN distribuidora dis ON j.id_distribuidora = dis.id
                JOIN genero g ON j.id_genero = g.id
                {where_clause}
            """)
            juegos_rows = db.session.execute(sql).fetchall()
        except Exception:
            juegos_rows = []

    juegos_base = [
        ViewTienda(
            tipo_producto="Juego Base",
            id_producto=row.id_producto if hasattr(row, 'id_producto') else row[0],
            nombre=row.nombre if hasattr(row, 'nombre') else row[1],
            precio=float(row.precio if hasattr(row, 'precio') else row[2]),
            desarrolladora=row.desarrolladora if hasattr(row, 'desarrolladora') else row[3],
            distribuidora=row.distribuidora if hasattr(row, 'distribuidora') else row[4],
            genero=row.genero if hasattr(row, 'genero') else row[5],
            fecha_creacion=row.fecha_creacion if hasattr(row, 'fecha_creacion') else row[6],
        )
        for row in juegos_rows
    ]

    # --- 2. Consulta de DLCS (IdCategoria == 2) ---
    dlcs_rows = []
    try:
        dlcs_query = (
            db.session.query(
                Producto.id.label("id_producto"),
                Producto.nombre.label("nombre"),
                Producto.precio.label("precio"),
                Desarrolladora.nombre.label("desarrolladora"),
                Distribuidora.nombre.label("distribuidora"),
                Genero.nombre.label("genero"),
                Producto.date_create.label("fecha_creacion"),
            )
            .join(Dlc, Dlc.id_producto == Producto.id)
            .outerjoin(Desarrolladora, Dlc.id_desarrolladora == Desarrolladora.id)
            .outerjoin(Distribuidora, Dlc.id_distribuidora == Distribuidora.id)
            .outerjoin(Genero, Dlc.id_genero == Genero.id)
            .filter(Producto.id_categoria == 2)
        )

        if productos_comprados_ids:
            dlcs_query = dlcs_query.filter(~Producto.id.in_(productos_comprados_ids))

        dlcs_rows = dlcs_query.all()
    except (ProgrammingError, Exception) as e:
        # Fallback: raw SQL query para DLCs
        try:
            where_clause = f"WHERE p.id_categoria = 2"
            if productos_comprados_ids:
                ids_str = ",".join(str(id) for id in productos_comprados_ids)
                where_clause += f" AND p.id NOT IN ({ids_str})"
            
            sql = text(f"""
                SELECT 
                    p.id as id_producto,
                    p.nombre as nombre,
                    p.precio as precio,
                    des.nombre as desarrolladora,
                    dis.nombre as distribuidora,
                    g.nombre as genero,
                    p.DateCreate as fecha_creacion
                FROM producto p
                JOIN dlc d ON d.id_producto = p.id
                LEFT JOIN desarrolladora des ON d.id_desarrolladora = des.id
                LEFT JOIN distribuidora dis ON d.id_distribuidora = dis.id
                LEFT JOIN genero g ON d.id_genero = g.id
                {where_clause}
            """)
            dlcs_rows = db.session.execute(sql).fetchall()
        except Exception:
            dlcs_rows = []

    dlcs = [
        ViewTienda(
            tipo_producto="DLC",
            id_producto=row.id_producto if hasattr(row, 'id_producto') else row[0],
            nombre=row.nombre if hasattr(row, 'nombre') else row[1],
            precio=float(row.precio if hasattr(row, 'precio') else row[2]),
            desarrolladora=row.desarrolladora if hasattr(row, 'desarrolladora') else (row[3] or "Desconocida"),
            distribuidora=row.distribuidora if hasattr(row, 'distribuidora') else (row[4] or "Desconocida"),
            genero=row.genero if hasattr(row, 'genero') else (row[5] or "Desconocido"),
            fecha_creacion=row.fecha_creacion if hasattr(row, 'fecha_creacion') else row[6],
        )
        for row in dlcs_rows
    ]

    # --- 3. Unión Juegos + DLCs (como en Concat) ---
    productos = juegos_base + dlcs

    # --- 4. Filtros en memoria (como en LINQ) ---
    if search_string:
        s = search_string.lower()
        productos = [p for p in productos if s in p.nombre.lower()]

    if filter_distribuidora:
        fd = filter_distribuidora.lower()
        productos = [p for p in productos if fd in (p.distribuidora or "").lower()]

    if filter_desarrolladora:
        fdev = filter_desarrolladora.lower()
        productos = [p for p in productos if fdev in (p.desarrolladora or "").lower()]

    # --- 5. Ordenación dinámica ---
    if sort_order == "name_asc":
        productos.sort(key=lambda p: p.nombre.lower())
    elif sort_order == "date_desc":
        productos.sort(key=lambda p: p.fecha_creacion, reverse=True)
    else:
        # Comportamiento por defecto: ordenar por nombre
        productos.sort(key=lambda p: p.nombre.lower())

    # --- 6. Paginado manual ---
    total_count = len(productos)
    total_pages = (total_count + page_size - 1) // page_size if total_count > 0 else 1

    if page_number > total_pages and total_pages > 0:
        page_number = total_pages

    start = (page_number - 1) * page_size
    end = start + page_size
    paged_productos = productos[start:end]

    # --- 7. Pasar datos a la vista ---
    return render_template(
        "tienda/index.html",
        productos=paged_productos,
        current_page=page_number,
        total_pages=total_pages,
        current_filter=search_string,
        current_sort=sort_order,
        current_filter_distribuidora=filter_distribuidora,
        current_filter_desarrolladora=filter_desarrolladora,
    )
