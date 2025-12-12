# controllers/amigos_controller.py

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
)
from datetime import datetime
from sqlalchemy import or_
from db_models import db, Amigo, Usuario

amigos_bp = Blueprint("amigos", __name__, url_prefix="/amigos")


# ----------------------------
# LISTAR AMIGOS (Index)
# ----------------------------

@amigos_bp.route("/amigos", methods=["GET"])
def index():
    """
    Equivalente a:
    public async Task<IActionResult> Index(string searchString)
    """
    # 0. Obtener el ID del usuario logeado (antes Claims, ahora session)
    user_id = session.get("user_id")
    if not user_id:
        # En C#: RedirectToAction("Login", "Account")
        return redirect(url_for("account.login_get"))

    search_string = request.args.get("searchString", default="", type=str)

    # 1. Buscar amigos del usuario logeado (bidireccional)
    #   WHERE (id_usuario == user_id OR id_amigo == user_id) AND estado == 'aceptado'
    amigos_q = (
        db.session.query(Amigo)
        .filter(
            Amigo.estado == "aceptado",
            ((Amigo.id_usuario == user_id) | (Amigo.id_amigo == user_id)),
        )
    )

    amigos_rows = amigos_q.all()

    # Proyección al "ViewAmigo" (lista de dicts equivalente)
    lista_amigos = []
    for a in amigos_rows:
        # Determinar quién es el amigo (si yo soy el usuario, el amigo es id_amigo; y viceversa)
        if a.id_usuario == user_id:
            amigo_id = a.id_amigo
        else:
            amigo_id = a.id_usuario
        
        # Buscar el usuario amigo
        amigo_usuario = Usuario.query.filter_by(id=amigo_id).first()

        if not amigo_usuario:
            continue

        lista_amigos.append(
            {
                "id_amigo": amigo_usuario.id,
                "nombre": amigo_usuario.nombre,
                "email": amigo_usuario.email,
                "es_amigo": True,
            }
        )

    # 2. Filtro de búsqueda por nombre o correo (similar a .Where(...) de C#)
    if search_string:
        s = search_string.lower()
        lista_amigos = [
            a
            for a in lista_amigos
            if (a["nombre"] and s in a["nombre"].lower())
            or (a["correo"] and s in a["correo"].lower())
        ]

    # 3. Renderizar vista
    # En Razor: return View(listaAmigos);
    # En Flask: pasamos la lista como "amigos"
    return render_template(
        "amigos/index.html",
        amigos=lista_amigos,
        searchString=search_string,
    )


# ----------------------------
# ELIMINAR AMIGO (POST)
# ----------------------------

@amigos_bp.route("/amigos/eliminar", methods=["POST"])
def eliminar_amigo():
    """
    Equivalente a:
    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> EliminarAmigo(int idAmigo)
    """
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("account.login_get"))

    # idAmigo viene del form
    try:
        id_amigo = int(request.form.get("idAmigo"))
    except (TypeError, ValueError):
        # Si algo viene mal, solo redirigimos
        return redirect(url_for("amigos.index"))

    # 1. Buscar la relación de amistad entre los usuarios
    amistad = (
        db.session.query(Amigo)
        .filter(
            ((Amigo.id_usuario == user_id) & (Amigo.id_amigo == id_amigo)) |
            ((Amigo.id_amigo == user_id) & (Amigo.id_usuario == id_amigo))
        )
        .first()
    )

    if amistad:
        # 2. Eliminar la relación de amistad
        db.session.delete(amistad)
        db.session.commit()

    # 3. Redirigir a la vista de amigos
    return redirect(url_for("amigos.index"))
