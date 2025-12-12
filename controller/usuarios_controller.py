# controllers/usuarios_controller.py

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime

from db_models import db, Usuario, Amigo, DetalleVenta, Venta, Producto

usuarios_bp = Blueprint(
    "usuarios",
    __name__,
    url_prefix="/usuarios"       # URL base: /usuarios
)


@usuarios_bp.route("/", methods=["GET"])
@login_required
def index():
    search_string = request.args.get("searchString", default="", type=str)

    # 1. ID del usuario logueado
    id_usuario_logeado = current_user.id

    # 2. IDs de amigos activos (estado == 'aceptado')
    amigos_activos_ids = (
        db.session.query(Amigo)
        .filter(
            Amigo.estado == "aceptado",
            (Amigo.id_usuario == id_usuario_logeado) |
            (Amigo.id_amigo == id_usuario_logeado)
        )
        .all()
    )

    amigos_ids = []
    for a in amigos_activos_ids:
        if a.id_usuario == id_usuario_logeado:
            amigos_ids.append(a.id_amigo)
        else:
            amigos_ids.append(a.id_usuario)

    # 3. Consulta base de usuarios activos (excluyendo amigos y a uno mismo)
    query = (
        db.session.query(Usuario)
        .filter(
            Usuario.id.notin_(amigos_ids if amigos_ids else [0]),
            Usuario.id != id_usuario_logeado
        )
    )

    # 4. Filtro de búsqueda
    if search_string:
        search_string_trim = search_string.strip()
        try:
            search_id = int(search_string_trim)
        except ValueError:
            search_id = None

        if search_id is not None:
            query = query.filter(
                (Usuario.nombre.ilike(f"%{search_string_trim}%")) |
                (Usuario.id == search_id)
            )
        else:
            query = query.filter(Usuario.nombre.ilike(f"%{search_string_trim}%"))

    usuarios_db = query.all()

    # 5. Proyección a ViewUsuario con subconsultas para juegos y items
    usuarios_view = []
    for u in usuarios_db:
        # Cantidad de Juegos/DLC (categoría 1 o 2)
        cantidad_juegos = (
            db.session.query(DetalleVenta)
            .join(Venta, DetalleVenta.id_venta == Venta.id)
            .join(Producto, DetalleVenta.id_producto == Producto.id)
            .filter(
                Venta.id_usuario == u.id,
                Venta.status == True,
                Producto.id_categoria.in_([1, 2])
            )
            .count()
        )

        # Cantidad de Items (categoría 3)
        cantidad_items = (
            db.session.query(DetalleVenta)
            .join(Venta, DetalleVenta.id_venta == Venta.id)
            .join(Producto, DetalleVenta.id_producto == Producto.id)
            .filter(
                Venta.id_usuario == u.id,
                Venta.status == True,
                Producto.id_categoria == 3
            )
            .count()
        )

        usuarios_view.append(
            ViewUsuario(
                id_usuario=u.id,
                nombre=u.nombre,
                cantidad_juegos=cantidad_juegos,
                cantidad_items=cantidad_items,
            )
        )

    return render_template(
        "usuarios/index.html",  # equivalente a Views/Usuarios/Index.cshtml
        usuarios=usuarios_view,
        search_string=search_string,
    )


@usuarios_bp.route("/agregar-amigo", methods=["POST"])
@login_required
def agregar_amigo():
    id_usuario = request.form.get("idUsuario", type=int)

    if id_usuario is None:
        flash("Usuario inválido.", "error")
        return redirect(url_for("usuarios.index"))

    id_usuario_logeado = current_user.id

    # No puedes agregarte a ti mismo
    if id_usuario_logeado == id_usuario:
        flash("No puedes agregarte a ti mismo como amigo.", "error")
        return redirect(url_for("usuarios.index"))

    # Buscar relación existente
    amistad = (
        db.session.query(Amigo)
        .filter(
            ((Amigo.id_usuario == id_usuario_logeado) & (Amigo.id_amigo == id_usuario)) |
            ((Amigo.id_amigo == id_usuario_logeado) & (Amigo.id_usuario == id_usuario))
        )
        .first()
    )

    now = datetime.utcnow()

    if amistad is None:
        # Crear nueva amistad
        nueva_amistad = Amigo(
            id_usuario=id_usuario_logeado,
            id_amigo=id_usuario,
            estado="aceptado",
        )
        db.session.add(nueva_amistad)
        db.session.commit()
        flash("Amigo agregado con éxito.", "success")

    else:
        # Cambiar estado a aceptado
        if amistad.estado != "aceptado":
            amistad.estado = "aceptado"
            db.session.commit()
            flash("Amistad actualizada con éxito.", "success")
        else:
            flash("Ya eres amigo de este usuario.", "info")

    return redirect(url_for("usuarios.index"))
