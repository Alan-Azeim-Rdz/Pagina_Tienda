# controllers/inventario_controller.py

from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from sqlalchemy import func

from db_models import db, Venta, DetalleVenta, Item, Producto, Juego

inventario_bp = Blueprint("inventario", __name__, url_prefix="/inventario")


@inventario_bp.route("/", methods=["GET"])
@login_required
def index():
    # --- 1. Leer parámetros de la query string ---
    sort_order = request.args.get("sortOrder", default="", type=str)
    search_string = request.args.get("searchString", default="", type=str)
    filter_rareza = request.args.get("filterRareza", default="", type=str)
    filter_tipo_item = request.args.get("filterTipoItem", default="", type=str)
    page_number = request.args.get("pageNumber", default=1, type=int)

    if page_number < 1:
        page_number = 1

    id_usuario_logeado = current_user.id  # viene de Flask-Login

    # --- 2. Ventas del usuario (solo activas) ---
    # Equivalente a:
    # var productosComprados = _context.Venta
    #   .Where(v => v.IdUsuario == idUsuarioLogeado && v.Status == true)
    #   .Join(_context.DetalleVenta, v => v.Id, dv => dv.IdVenta, ...
    productos_comprados_subq = (
        db.session.query(
            DetalleVenta.id_producto.label("id_producto"),
            DetalleVenta.precio_unitario.label("precio_unitario"),
            Venta.date_create.label("fecha_compra"),
        )
        .join(Venta, DetalleVenta.id_venta == Venta.id)
        .filter(Venta.id_usuario == id_usuario_logeado, Venta.status == True)
        .subquery()
    )

    # --- 3. Inventario SOLO de ÍTEMS ---
    # join con Item, Producto (nombre)
    base_query = (
        db.session.query(
            productos_comprados_subq.c.id_producto,
            productos_comprados_subq.c.precio_unitario,
            productos_comprados_subq.c.fecha_compra,
            Item.rareza,
            Producto.nombre.label("nombre_item"),
        )
        .join(Item, productos_comprados_subq.c.id_producto == Item.id_producto)
        .join(Producto, Item.id_producto == Producto.id)
    )

    # --- 4. BÚSQUEDA (por nombre de ítem) ---
    if search_string:
        like_str = f"%{search_string}%"
        base_query = base_query.filter(Producto.nombre.ilike(like_str))

    # --- 5. FILTRO POR RAREZA ---
    if filter_rareza:
        try:
            rareza_num = int(filter_rareza)
            base_query = base_query.filter(Item.rareza == rareza_num)
        except ValueError:
            base_query = base_query.filter(func.cast(Item.rareza, db.String).ilike(f"%{filter_rareza}%"))

    # --- 6. FILTRO POR TIPO DE ÍTEM ---
    # Removed: no hay TipoItem en los modelos
    # if filter_tipo_item:
    #     base_query = base_query.filter(TipoItem.nombre.ilike(f"%{filter_tipo_item}%"))

    # --- 7. ORDENAMIENTO ---
    if sort_order == "nombre_desc":
        base_query = base_query.order_by(Producto.nombre.desc())
    else:
        base_query = base_query.order_by(Producto.nombre.asc())

    # --- 8. PAGINADO ---
    page_size = 10
    total_count = base_query.count()
    total_pages = (total_count + page_size - 1) // page_size if total_count > 0 else 1

    if page_number > total_pages and total_pages > 0:
        page_number = total_pages

    items_raw = (
        base_query
        .limit(page_size)
        .offset((page_number - 1) * page_size)
        .all()
    )

    # Mapear a ViewInventarioItem
    items = []
    for row in items_raw:
        items.append(
            {
                "id_producto": row.id_producto,
                "nombre": row.nombre_item,
                "tipo_producto": "Item",
                "fecha_adquisicion": row.fecha_compra,
                "precio_pagado": float(row.precio_unitario),
                "rareza": row.rareza,
            }
        )

    # --- 9. Pasar info a la vista ---
    return render_template(
        "inventario/index.html",
        items=items,
        current_sort=sort_order,
        current_filter=search_string,
        current_filter_rareza=filter_rareza,
        current_filter_tipo_item=filter_tipo_item,
        current_page=page_number,
        total_pages=total_pages,
    )
