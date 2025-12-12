# controllers/tienda_items_controller.py

from flask import Blueprint, render_template, request
from flask_login import login_required
from sqlalchemy.orm import aliased

from db_models import db, Producto, Item, Categoria

tienda_items_bp = Blueprint(
    "tienda_items",
    __name__,
    url_prefix="/tienda-items"   # URL base: /tienda-items/
)


@tienda_items_bp.route("/", methods=["GET"])
@login_required
def index():
    # --- Parámetros de la query string (como en C#) ---
    search_string = request.args.get("searchString", default="", type=str)
    filter_rareza = request.args.get("filterRareza", default=None, type=int)
    page_number = request.args.get("pageNumber", default=1, type=int)
    page_size = request.args.get("pageSize", default=10, type=int)

    if page_number < 1:
        page_number = 1
    if page_size < 1:
        page_size = 10

    # Aliased para el producto del juego origen
    ProductoJuegoOrigen = aliased(Producto)

    # --- 1. Consulta base, replicando los LEFT JOINs de LINQ ---
    query = (
        db.session.query(
            Producto.id.label("id"),
            Producto.nombre.label("nombre"),
            Item.rareza.label("rareza"),
            Producto.precio.label("precio"),
            ProductoJuegoOrigen.nombre.label("juego_origen_nombre"),
            Categoria.nombre.label("categoria_nombre"),
        )
        # LEFT JOIN Item
        .outerjoin(Item, Producto.id == Item.id_producto)
        # LEFT JOIN Producto p2 (juego origen)
        .outerjoin(ProductoJuegoOrigen, Item.id_juego_origen == ProductoJuegoOrigen.id)
        # LEFT JOIN Categoria
        .outerjoin(Categoria, Producto.id_categoria == Categoria.id)
        # Solo productos de tipo "Item"
        .filter(Producto.id_categoria == 3)
    )

    # --- 2. Filtros condicionales ---
    if search_string:
        like_val = f"%{search_string}%"
        query = query.filter(Producto.nombre.ilike(like_val))

    if filter_rareza is not None:
        query = query.filter(Item.rareza == filter_rareza)

    # Orden por nombre (como .OrderBy(x => x.Nombre))
    query = query.order_by(Producto.nombre.asc())

    # --- 3. Paginación ---
    total_count = query.count()
    total_pages = (total_count + page_size - 1) // page_size if total_count > 0 else 1

    if page_number > total_pages and total_pages > 0:
        page_number = total_pages

    offset = (page_number - 1) * page_size

    rows = (
        query
        .offset(offset)
        .limit(page_size)
        .all()
    )

    # Proyección al ViewModel (lista de dicts)
    items = [
        {
            "producto_id": row.id,
            "producto_nombre": row.nombre,
            "item_rareza": row.rareza,
            "producto_precio": float(row.precio),
            "juego_origen_nombre": row.juego_origen_nombre,
            "categoria_nombre": row.categoria_nombre,
        }
        for row in rows
    ]

    # --- 4. Enviar datos a la plantilla ---
    return render_template(
        "tienda_items/index.html",   # equivalente a Views/TiendaItems/Index.cshtml
        items=items,
        current_page=page_number,
        total_pages=total_pages,
        search_string=search_string,
        filter_rareza=filter_rareza,
        page_size=page_size,
    )
