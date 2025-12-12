# controllers/account_controller.py

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    current_app,
)
from sqlalchemy import func, text
from sqlalchemy.exc import ProgrammingError
from db_models import db, Usuario, TipoUsuario, Pais, Estado, Ciudad, CodigoPostal, Direccion
import hashlib
import os
import base64
import re
from datetime import datetime

account_bp = Blueprint("account", __name__, url_prefix="/account")


# ----------------------------
#  helpers de password
# ----------------------------

HEX_SHA256_REGEX = re.compile(r"^[0-9a-fA-F]{64}$")


def is_hex_sha256(s: str) -> bool:
    if not s:
        return False
    return bool(HEX_SHA256_REGEX.match(s))


def compute_sha256_hex(text: str) -> str:
    h = hashlib.sha256()
    h.update((text or "").encode("utf-8"))
    return h.hexdigest().upper()


def hash_password_pbkdf2(password: str) -> str:
    """
    Equivalente a HashPasswordSha256 de tu C#:
      - Salt 16 bytes
      - Hash 20 bytes
      - Iteraciones 10000
      - SHA256
      - Se guarda salt+hash en Base64
    """
    SALT_SIZE = 16
    HASH_SIZE = 20
    ITERATIONS = 10000

    salt = os.urandom(SALT_SIZE)
    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, ITERATIONS, dklen=HASH_SIZE
    )
    data = salt + derived
    return base64.b64encode(data).decode("utf-8")


def verify_password(stored: str, provided: str) -> bool:
    """
    Soporta:
    - Formato viejo: SHA256 hex (64 chars)
    - Formato nuevo: PBKDF2+SHA256 en Base64 (salt+hash)
    Esto mejora un poco tu código original (donde solo verificabas hex),
    pero respeta los mismos formatos de almacenamiento.
    """
    if not stored:
        return False

    # Caso 1: formateo viejo HEX
    if is_hex_sha256(stored):
        return compute_sha256_hex(provided) == stored.upper()

    # Caso 2: formato PBKDF2 Base64 (salt + hash)
    try:
        raw = base64.b64decode(stored)
    except Exception:
        return False

    SALT_SIZE = 16
    HASH_SIZE = 20
    ITERATIONS = 10000

    if len(raw) != SALT_SIZE + HASH_SIZE:
        return False

    salt = raw[:SALT_SIZE]
    stored_hash = raw[SALT_SIZE:]

    derived = hashlib.pbkdf2_hmac(
        "sha256", provided.encode("utf-8"), salt, ITERATIONS, dklen=HASH_SIZE
    )
    return derived == stored_hash


def get_user_role_from_db(id_tipo_usuario: int) -> str:
    try:
        tipo = (
            db.session.query(TipoUsuario)
            .filter(TipoUsuario.id == id_tipo_usuario)
            .first()
        )
        return tipo.nombre if tipo else "Estandar"
    except Exception as e:
        # Fallback: raw SQL query to get just the nombre
        from sqlalchemy import text
        try:
            result = db.session.execute(text("SELECT TOP 1 nombre FROM tipo_usuario WHERE id = ?"), (id_tipo_usuario,))
            row = result.fetchone()
            return row[0] if row else "Estandar"
        except:
            return "Estandar"


# ================ HELPERS REUTILIZABLES PARA OTROS CONTROLADORES ================

def get_productos_comprados_por_usuario(user_id: int) -> list:
    """Obtiene lista de IDs de productos comprados por el usuario (solo ventas activas)"""
    if not user_id:
        return []
    try:
        from db_models import Venta, DetalleVenta
        rows = (
            db.session.query(DetalleVenta.id_producto)
            .join(Venta, DetalleVenta.id_venta == Venta.id)
            .filter(Venta.id_usuario == user_id, Venta.status == True)
            .distinct()
            .all()
        )
        return [row[0] for row in rows]
    except Exception:
        # Fallback: raw SQL
        try:
            sql = text("""
                SELECT DISTINCT dv.id_producto
                FROM detalleventa dv
                JOIN venta v ON dv.id_venta = v.id
                WHERE v.id_usuario = :user_id AND v.status = 1
            """)
            rows = db.session.execute(sql, {"user_id": user_id}).fetchall()
            return [row[0] for row in rows]
        except:
            return []


def get_usuario_por_sesion(session_obj) -> dict:
    """Obtiene datos del usuario desde la sesión y retorna un dict con user_id y user_name"""
    user_id = session_obj.get("user_id")
    user_name = session_obj.get("user_name")
    return {"user_id": user_id, "user_name": user_name}


def validar_usuario_autenticado(session_obj, redirect_to="account.login"):
    """
    Valida que el usuario esté autenticado (en sesión).
    Si no está, retorna None; si sí, retorna el user_id.
    """
    user_id = session_obj.get("user_id")
    if not user_id:
        return None
    return user_id


# ----------------------------
#  Rutas GET
# ----------------------------


@account_bp.route("/login", methods=["GET", "POST"])
def login():
    """Maneja tanto GET como POST para login"""
    if request.method == "GET":
        # GET: mostrar formulario
        return render_template("account/login.html")
    
    # POST: procesar login
    form = request.form

    # Aceptar múltiples variantes de nombres de campo (plantillas usan lowercase)
    email_usuario = (
        (form.get("Email") or form.get("Correo") or form.get("correo") or "")
        .strip()
        .lower()
    )
    contraseña = form.get("Contraseña") or form.get("contrasena") or form.get("Contrasena")
    
    if not email_usuario or not contraseña:
        flash("Email y contraseña son requeridos.", "error")
        return render_template("account/login.html", form=form)
    
    # Intentar buscar usuario por email usando el ORM. Si el esquema de la BD
    # no coincide con los modelos (columnas renombradas), puede lanzarse
    # ProgrammingError; en ese caso hacemos fallback a SQL crudo usando la
    # columna 'correo' (presente en la BD actual).
    usuario = None
    stored_password = None
    user_row = None
    try:
        usuario = (
            db.session.query(Usuario)
            .filter(func.lower(Usuario.email) == email_usuario)
            .first()
        )

        if usuario:
            stored_password = getattr(usuario, "password", None)
    except ProgrammingError:
        # Fallback: usar SQL directo buscando por 'correo'
        sql = text("SELECT * FROM usuario WHERE lower(correo) = :email")
        user_row = db.session.execute(sql, {"email": email_usuario}).mappings().first()
        if user_row:
            # posibles nombres de columna para la contraseña según la BD
            pw_keys = ["password", "contrasena", "contraseña", "contraseña", "contrasena"]
            for k in pw_keys:
                if k in user_row:
                    stored_password = user_row[k]
                    break

    # Si no encontramos usuario por ninguno de los métodos
    if not usuario and not user_row:
        flash("Email o contraseña incorrectos.", "error")
        return render_template("account/login.html", form=form)

    # Verificar contraseña encontrada
    if not stored_password or not verify_password(stored_password, contraseña):
        flash("Email o contraseña incorrectos.", "error")
        return render_template("account/login.html", form=form)
    
    # Usuario bloqueado - puede venir del ORM o del row mapeado
    bloqueado = None
    if usuario is not None:
        bloqueado = getattr(usuario, "bloqueado", None)
    else:
        # nombres posibles en BD
        for k in ("bloqueado", "Status", "status"):
            if user_row and k in user_row:
                bloqueado = user_row[k]
                break

    if bloqueado:
        flash("Tu cuenta está bloqueada.", "error")
        return render_template("account/login.html", form=form)
    
    # Login exitoso - guardar en sesión
    # Guardar en sesión los datos según origen (ORM vs row)
    if usuario is not None:
        session["user_id"] = usuario.id
        session["user_name"] = usuario.nombre
        session["user_role"] = get_user_role_from_db(usuario.id_tipo_usuario)
    else:
        session["user_id"] = user_row.get("Id")
        session["user_name"] = user_row.get("nombre")
        session["user_role"] = get_user_role_from_db(user_row.get("Id_tipo_usuario"))
    session.permanent = True
    
    # Flash message using the correct variable
    nombre = usuario.nombre if usuario else user_row.get("nombre", "Usuario")
    flash(f"Bienvenido {nombre}!", "success")
    return redirect(url_for("tienda.index"))



@account_bp.route("/register", methods=["GET", "POST"])
def register():
    """Maneja tanto GET como POST para registro"""
    if request.method == "GET":
        # GET: mostrar formulario
        return render_template("account/register.html")
    
    # POST: procesar registro
    # Emula Register(RegisterViewModel model)
    form = request.form

    # Campos esperados — algunas plantillas usan nombres en minúscula
    required_fields = [
        ("Nombre", "nombre"),
        ("ApellidoP", "apellido_p"),
        ("ApellidoM", "apellido_m"),
        ("Correo", "correo"),
        ("Contraseña", "contrasena"),
        ("ConfirmarContraseña", "confirmar_contrasena"),
        ("Telefono", "telefono"),
        ("Calle", "calle"),
        ("Colonia", "colonia"),
        ("Ciudad", "ciudad"),
        ("CodigoPostal", "codigo_postal"),
        ("Estado", "estado"),
        ("Pais", "pais"),
    ]

    # Validación de campos obligatorios
    for f in required_fields:
        # f puede ser una tupla (variante_original, variante_template)
        if isinstance(f, tuple):
            a, b = f
            val = form.get(a) or form.get(b)
        else:
            val = form.get(f)

        if not val or not str(val).strip():
            flash("Todos los campos son obligatorios.", "error")
            return render_template("account/register.html", form=form)

    # Obtener valores aceptando variantes de nombre
    def get_first(*keys, default=""):
        for k in keys:
            v = form.get(k)
            if v:
                return v
        return default

    nombre = get_first("Nombre", "nombre").strip()
    apellido_p = get_first("ApellidoP", "apellido_p").strip()
    apellido_m = get_first("ApellidoM", "apellido_m").strip()
    correo = get_first("Correo", "correo").strip().lower()
    contraseña = get_first("Contraseña", "contrasena")
    confirmar_contraseña = get_first("ConfirmarContraseña", "confirmar_contrasena")
    telefono = get_first("Telefono", "telefono").strip()
    calle = get_first("Calle", "calle").strip()
    colonia = get_first("Colonia", "colonia").strip()
    ciudad_nombre = get_first("Ciudad", "ciudad").strip()
    cp_nombre = get_first("CodigoPostal", "codigo_postal").strip()
    estado_nombre = get_first("Estado", "estado").strip()
    pais_nombre = get_first("Pais", "pais").strip()

    if contraseña != confirmar_contraseña:
        flash("Las contraseñas no coinciden.", "error")
        return render_template("account/register.html", form=form)

    if not correo:
        flash("El correo es inválido.", "error")
        return render_template("account/register.html", form=form)

    # Correo ya registrado (intentamos ORM; si falla por diferencias de esquema,
    # hacemos un fallback por SQL crudo y un registro mínimo)
    try:
        existe = (
            db.session.query(Usuario)
            .filter(func.lower(Usuario.email) == correo)
            .first()
        )
        if existe:
            flash("Este correo ya está registrado.", "error")
            return render_template("account/register.html", form=form)
    except ProgrammingError:
        db.session.rollback()
        current_app.logger.exception("ORM select failed, usando fallback crudo para comprobar/crear usuario")

        # Fallback: comprobar si existe por 'correo' en la BD real
        try:
            q = text("SELECT TOP 1 Id, correo FROM usuario WHERE lower(correo) = :correo")
            row = db.session.execute(q, {"correo": correo}).mappings().first()
            if row:
                flash("Este correo ya está registrado.", "error")
                return render_template("account/register.html", form=form)

            # Obtener Id del tipo de usuario 'Estandar' si existe
            tipo_q = text("SELECT TOP 1 Id, nombre FROM tipo_usuario WHERE lower(nombre) = 'estandar'")
            tipo_row = db.session.execute(tipo_q).mappings().first()
            tipo_id = tipo_row['Id'] if tipo_row and 'Id' in tipo_row else 1

            # Detectar columna de contraseña en la BD (puede contener caracteres especiales)
            pw_row = db.session.execute(
                text("SELECT TOP 1 COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='usuario' AND COLUMN_NAME LIKE '%contras%'")
            ).fetchone()
            pw_col = pw_row[0] if pw_row else "contrase\u00f1a"

            # Insertar usuario mínimo (sin direccion creada) usando nombres de columnas existentes
            cols = f"nombre, apellido_P, apellido_M, correo, [{pw_col}], telefono, Id_direccion, Id_tipo_usuario, Status, DateCreate"
            insert_sql = text(
                f"INSERT INTO usuario ({cols}) OUTPUT inserted.Id VALUES (:nombre, :apellido_P, :apellido_M, :correo, :contrasena, :telefono, NULL, :Id_tipo_usuario, 0, GETDATE())"
            )

            # Intentar reutilizar una direccion existente si la columna no acepta NULL
            dir_row = db.session.execute(text("SELECT TOP 1 Id FROM direccion")).fetchone()
            id_direccion_val = dir_row[0] if dir_row else None

            if not id_direccion_val:
                # No hay direcciones en la BD; no podemos insertar usuario sin dirección
                flash("La base de datos requiere una dirección; crea al menos una dirección en la BD o usa el registro normal.", "error")
                return render_template("account/register.html", form=form)

            params = {
                "nombre": nombre,
                "apellido_P": apellido_p,
                "apellido_M": apellido_m,
                "correo": correo,
                "contrasena": hash_password_pbkdf2(contraseña),
                "telefono": telefono,
                "Id_tipo_usuario": tipo_id,
            }

            # reemplazar NULL Id_direccion con el Id existente
            # el SQL construido usa NULL literal; en su lugar, actualizamos la query para pasar el Id
            insert_sql = text(
                f"INSERT INTO usuario ({cols}) OUTPUT inserted.Id VALUES (:nombre, :apellido_P, :apellido_M, :correo, :contrasena, :telefono, :Id_direccion, :Id_tipo_usuario, 0, GETDATE())"
            )
            params["Id_direccion"] = id_direccion_val

            res = db.session.execute(insert_sql, params)
            new_id = None
            try:
                new_id = res.scalar()
            except Exception:
                row2 = res.fetchone()
                if row2:
                    new_id = row2[0]

            db.session.commit()

            if not new_id:
                raise RuntimeError("No se obtuvo Id del usuario insertado por SQL crudo")

            session["user_id"] = int(new_id)
            session["user_name"] = nombre
            session["user_role"] = tipo_row['nombre'] if tipo_row and 'nombre' in tipo_row else 'Estandar'

            return redirect(url_for("tienda.index"))
        except Exception:
            db.session.rollback()
            current_app.logger.exception("Error en fallback crudo de registro")
            flash("Ocurrió un error al crear la cuenta (fallback). Revisa el servidor.", "error")
            return render_template("account/register.html", form=form)

    # ---------- PAÍS ----------
    pais = (
        db.session.query(Pais)
        .filter(func.lower(Pais.nombre) == pais_nombre.lower())
        .first()
    )
    if not pais:
        pais = Pais(
            nombre=pais_nombre,
            codigo="",
        )
        db.session.add(pais)
        db.session.commit()

    # ---------- ESTADO ----------
    estado = (
        db.session.query(Estado)
        .filter(
            func.lower(Estado.nombre) == estado_nombre.lower(),
            Estado.id_pais == pais.id,
        )
        .first()
    )
    if not estado:
        estado = Estado(
            nombre=estado_nombre,
            id_pais=pais.id,
        )
        db.session.add(estado)
        db.session.commit()

    # ---------- CIUDAD ----------
    ciudad = (
        db.session.query(Ciudad)
        .filter(
            func.lower(Ciudad.nombre) == ciudad_nombre.lower(),
            Ciudad.id_estado == estado.id,
        )
        .first()
    )
    if not ciudad:
        ciudad = Ciudad(
            nombre=ciudad_nombre,
            id_estado=estado.id,
        )
        db.session.add(ciudad)
        db.session.commit()

    # ---------- CÓDIGO POSTAL ----------
    cp = (
        db.session.query(CodigoPostal)
        .filter(
            CodigoPostal.codigo == cp_nombre,
            CodigoPostal.id_ciudad == ciudad.id,
        )
        .first()
    )
    if not cp:
        cp = CodigoPostal(
            codigo=cp_nombre,
            id_ciudad=ciudad.id,
        )
        db.session.add(cp)
        db.session.commit()

    # ---------- DIRECCIÓN ----------
    direccion = (
        db.session.query(Direccion)
        .filter(
            func.lower(Direccion.calle) == calle.lower(),
            Direccion.id_codigo_postal == cp.id,
        )
        .first()
    )
    if not direccion:
        direccion = Direccion(
            calle=calle,
            numero="",
            id_codigo_postal=cp.id,
        )
        db.session.add(direccion)
        db.session.commit()

    # ---------- TIPO DE USUARIO (Estandar) ----------
    tipo_usuario_normal = (
        db.session.query(TipoUsuario)
        .filter(TipoUsuario.nombre == "Estandar")
        .first()
    )
    if not tipo_usuario_normal:
        flash(
            "No se encontró el tipo de usuario estándar en la base de datos.",
            "error",
        )
        return render_template("account/register.html", form=form)

    # ---------- CREAR USUARIO ----------
    nuevo_usuario = Usuario(
        nombre=nombre,
        apellido=apellido_p + " " + apellido_m,
        email=correo,
        password=hash_password_pbkdf2(contraseña),
        telefono=telefono,
        id_direccion=direccion.id,
        id_tipo_usuario=tipo_usuario_normal.id,
        nombre_usuario=correo.split("@")[0],
    )

    db.session.add(nuevo_usuario)
    try:
        db.session.add(nuevo_usuario)
        db.session.commit()
    except ProgrammingError:
        # Si hay un error de esquema (nombres de columnas distintos), intentar
        # fallback por SQL crudo usando nombres detectados en la BD existente.
        db.session.rollback()
        current_app.logger.exception("ORM commit failed, intentando fallback SQL crudo para crear usuario")

        try:
            # Intentamos insertar en la tabla `usuario` con columnas observadas
            sql = text(
                """
                INSERT INTO usuario
                  (nombre, apellido_P, apellido_M, correo, contrase�a, telefono, Id_direccion, Id_tipo_usuario, Status, DateCreate)
                OUTPUT inserted.Id
                VALUES
                  (:nombre, :apellido_P, :apellido_M, :correo, :contrasena, :telefono, :Id_direccion, :Id_tipo_usuario, 0, GETDATE())
                """
            )

            params = {
                "nombre": nombre,
                "apellido_P": apellido_p,
                "apellido_M": apellido_m,
                "correo": correo,
                "contrasena": hash_password_pbkdf2(contraseña),
                "telefono": telefono,
                "Id_direccion": direccion.id if direccion and getattr(direccion, 'id', None) else None,
                "Id_tipo_usuario": tipo_usuario_normal.id if tipo_usuario_normal else 1,
            }

            res = db.session.execute(sql, params)
            new_id = None
            try:
                new_id = res.scalar()
            except Exception:
                row = res.fetchone()
                if row:
                    new_id = row[0]

            db.session.commit()

            if not new_id:
                raise RuntimeError("No se obtuvo Id del usuario insertado por SQL crudo")

            # Guardar en sesión
            session["user_id"] = int(new_id)
            session["user_name"] = nombre
            session["user_role"] = tipo_usuario_normal.nombre if tipo_usuario_normal else "Estandar"

            return redirect(url_for("tienda.index"))
        except Exception as ex:
            db.session.rollback()
            current_app.logger.exception("Fallback SQL crudo falló al insertar usuario")
            flash("Ocurrió un error al crear la cuenta. Revisa el servidor.", "error")
            return render_template("account/register.html", form=form)
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception("Error al crear usuario")
        flash("Ocurrió un error al crear la cuenta. Revisa el servidor.", "error")
        return render_template("account/register.html", form=form)

    # Guardar "claims" en la sesión
    session["user_id"] = nuevo_usuario.id
    session["user_name"] = nuevo_usuario.nombre
    session["user_role"] = tipo_usuario_normal.nombre

    # Redirección a la Tienda después de registrarse
    return redirect(url_for("tienda.index"))


@account_bp.route("/logout", methods=["GET"])
def logout():
    """Logout del usuario"""
    session.clear()
    flash("Has cerrado sesión exitosamente.", "success")
    return redirect(url_for("home.index"))


@account_bp.route("/profile", methods=["GET"])
def profile():
    """Ver perfil del usuario logeado"""
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("account.login"))
    
    usuario = db.session.query(Usuario).filter_by(id=user_id).first()
    if not usuario:
        session.clear()
        return redirect(url_for("account.login"))
    
    tipo_usuario = db.session.query(TipoUsuario).filter_by(id=usuario.id_tipo_usuario).first()
    
    return render_template(
        "account/profile.html",
        usuario=usuario,
        tipo_usuario=tipo_usuario.nombre if tipo_usuario else "Desconocido"
    )

