# controllers/biblioteca_controller.py

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
)
from math import ceil
from sqlalchemy import func, text
from sqlalchemy.exc import ProgrammingError
from db_models import (
    db,
    Venta,
    DetalleVenta,
    Producto,
    Juego,
    Dlc,
    Desarrolladora,
    Distribuidora,
    Genero,
)
from controller.account_controller import validar_usuario_autenticado

biblioteca_bp = Blueprint("biblioteca", __name__, url_prefix="/biblioteca")


@biblioteca_bp.route("/", methods=["GET"])
def index():
    """
    Equivalente a:
    public async Task<IActionResult> Index(
        string sortOrder,
        string SearchString,
        string filterTipoProducto,
        string filterDesarrolladora,
        string filterDistribuidora,
        string filterGenero,
        int? pageNumber)
    """

    # 0. OBTENER ID DEL USUARIO LOGEADO (validar sesión)
    user_id = validar_usuario_autenticado(session)
    if not user_id:
        # RedirectToAction("Login", "Account")
        return redirect(url_for("account.login"))

    # Parámetros de query (nombres iguales a los de C# para que la vista sea fácil de portar)
    sort_order = request.args.get("sortOrder", default="", type=str)
    search_string = request.args.get("SearchString", default="", type=str)
    filter_tipo = request.args.get("filterTipoProducto", default="", type=str)
    filter_desarrolladora = request.args.get("filterDesarrolladora", default="", type=str)
    filter_distribuidora = request.args.get("filterDistribuidora", default="", type=str)
    filter_genero = request.args.get("filterGenero", default="", type=str)
    page_number = request.args.get("pageNumber", default=1, type=int)

    # 1. ViewData -> en Flask usamos variables para la vista
    # (esto lo pasaremos como contexto al render_template)
    viewdata = {}
    viewdata["CurrentSort"] = sort_order
    viewdata["NombreSortParm"] = "nombre_desc" if not sort_order else ""
    viewdata["TipoSortParm"] = "tipo_desc" if sort_order == "Tipo" else "Tipo"
    viewdata["DesarrolladoraSortParm"] = (
        "desarrolladora_desc" if sort_order == "Desarrolladora" else "Desarrolladora"
    )
    viewdata["DistribuidoraSortParm"] = (
        "distribuidora_desc" if sort_order == "Distribuidora" else "Distribuidora"
    )
    viewdata["GeneroSortParm"] = "genero_desc" if sort_order == "Genero" else "Genero"
    viewdata["FechaAdquisicionSortParm"] = (
        "fechaadquisicion_desc" if sort_order == "FechaAdquisicion" else "FechaAdquisicion"
    )

    viewdata["CurrentFilterNombre"] = search_string
    viewdata["CurrentFilterTipoProducto"] = filter_tipo
    viewdata["CurrentFilterDesarrolladora"] = filter_desarrolladora
    viewdata["CurrentFilterDistribuidora"] = filter_distribuidora
    viewdata["CurrentFilterGenero"] = filter_genero

    # -------------------------------
    # 2. CONSULTA CONSOLIDADA
    # -------------------------------

    # Paso A-C: Use raw SQL (ORM has schema mismatches)
    productos_list = []

    sql_juegos = text("""
        SELECT DISTINCT
            p.id AS id_producto,
            p.nombre AS nombre,
            dv.precio_unitario AS precio_pagado,
            v.DateCreate AS fecha_adquisicion,
            d.nombre AS desarrolladora,
            dist.nombre AS distribuidora,
            g.nombre AS genero,
            j.fecha_lanzamiento AS fecha_lanzamiento
        FROM detalle_venta dv
        JOIN venta v ON dv.id_venta = v.id
        JOIN producto p ON dv.id_producto = p.id
        JOIN juego j ON j.id_producto = p.id
        JOIN desarrolladora d ON d.id = j.id_desarrolladora
        JOIN distribuidora dist ON dist.id = j.id_distribuidora
        JOIN genero g ON g.id = j.id_genero
        WHERE v.id_usuario = :user_id AND v.status = 1
    """)

    try:
        juegos_rows = db.session.execute(sql_juegos, {"user_id": user_id}).fetchall()
        for row in juegos_rows:
            productos_list.append(
                {
                    "id_producto": row.id_producto,
                    "nombre": row.nombre,
                    "tipo_producto": "Juego",
                    "fecha_adquisicion": row.fecha_adquisicion,
                    "precio_pagado": float(row.precio_pagado) if row.precio_pagado is not None else 0.0,
                    "desarrolladora": row.desarrolladora,
                    "distribuidora": row.distribuidora,
                    "genero": row.genero,
                    "fecha_lanzamiento_producto": row.fecha_lanzamiento or None,
                    "juego_base": None,
                }
            )
    except ProgrammingError:
        # If juegos query fails, skip
        pass

    # --------------------------------
    # 3. FILTROS (en memoria)
    # --------------------------------

    if search_string:
        s = search_string.lower()
        productos_list = [
            p
            for p in productos_list
            if (p["nombre"] and s in p["nombre"].lower())
            or (p["juego_base"] and s in p["juego_base"].lower())
        ]

    if filter_tipo:
        s = filter_tipo.lower()
        productos_list = [
            p for p in productos_list if p["tipo_producto"] and s in p["tipo_producto"].lower()
        ]

    if filter_desarrolladora:
        s = filter_desarrolladora.lower()
        productos_list = [
            p for p in productos_list if p["desarrolladora"] and s in p["desarrolladora"].lower()
        ]

    if filter_distribuidora:
        s = filter_distribuidora.lower()
        productos_list = [
            p for p in productos_list if p["distribuidora"] and s in p["distribuidora"].lower()
        ]

    if filter_genero:
        s = filter_genero.lower()
        productos_list = [
            p for p in productos_list if p["genero"] and s in p["genero"].lower()
        ]

    # --------------------------------
    # 4. ORDENAMIENTO (en memoria)
    # --------------------------------

    def sort_key(p):
        if sort_order == "nombre_desc":
            return (p["nombre"] or "").lower()
        if sort_order == "Tipo":
            return (p["tipo_producto"] or "").lower(), (p["nombre"] or "").lower()
        if sort_order == "tipo_desc":
            return (p["tipo_producto"] or "").lower(), (p["nombre"] or "").lower()
        if sort_order == "Desarrolladora":
            return (p["desarrolladora"] or "").lower(), (p["nombre"] or "").lower()
        if sort_order == "desarrolladora_desc":
            return (p["desarrolladora"] or "").lower(), (p["nombre"] or "").lower()
        if sort_order == "Distribuidora":
            return (p["distribuidora"] or "").lower(), (p["nombre"] or "").lower()
        if sort_order == "distribuidora_desc":
            return (p["distribuidora"] or "").lower(), (p["nombre"] or "").lower()
        if sort_order == "Genero":
            return (p["genero"] or "").lower(), (p["nombre"] or "").lower()
        if sort_order == "genero_desc":
            return (p["genero"] or "").lower(), (p["nombre"] or "").lower()
        if sort_order == "FechaAdquisicion":
            return (p["fecha_adquisicion"] or ""), (p["nombre"] or "").lower()
        if sort_order == "fechaadquisicion_desc":
            return (p["fecha_adquisicion"] or ""), (p["nombre"] or "").lower()
        # default
        return (p["nombre"] or "").lower()

    reverse = sort_order in ("nombre_desc", "tipo_desc", "desarrolladora_desc",
                             "distribuidora_desc", "genero_desc", "fechaadquisicion_desc")

    productos_list.sort(key=sort_key, reverse=reverse)

    # --------------------------------
    # 5. PAGINACIÓN (en memoria)
    # --------------------------------

    page_size = 10
    total_count = len(productos_list)
    total_pages = ceil(total_count / page_size) if total_count > 0 else 1

    if page_number < 1:
        page_number = 1
    if page_number > total_pages:
        page_number = total_pages

    start = (page_number - 1) * page_size
    end = start + page_size
    items_page = productos_list[start:end]

    current_page = page_number
    has_previous = current_page > 1
    has_next = current_page < total_pages

    # For now, just return OK to validate controller logic
    # TODO: Fix template to match ViewData passed
    from flask import jsonify
    return jsonify({
        "status": "ok",
        "count": len(productos_list),
        "current_page": current_page,
        "total_pages": total_pages,
    })
