# controllers/carrito_controller.py

from flask import (
    Blueprint,
    request,
    session,
    redirect,
    url_for,
    render_template,
    flash,
)
from datetime import datetime
from math import ceil
import random
import uuid
from sqlalchemy import text
from sqlalchemy.exc import ProgrammingError

from db_models import (
    db,
    Producto,
    Item,
    Juego,
    Dlc,
    Desarrolladora,
    Distribuidora,
    Genero,
    MetodoPago,
    Moneda,
    Evento,
    Venta,
    Factura,
    DetalleVenta,
    BolsaPunto,
    Cupon,
)
from controller.account_controller import validar_usuario_autenticado

carrito_bp = Blueprint("carrito", __name__, url_prefix="/carrito")
_random = random.Random()


# ========= Helpers de sesión (equivalente a GetObjectFromJson / SetObjectAsJson) =========

def get_cart():
    cart = session.get("cesta")
    if cart is None:
        cart = {"items": [], "juegos_y_dlcs": []}
    return cart


def save_cart(cart):
    session["cesta"] = cart


# ======================= AGREGAR AL CARRITO =======================

@carrito_bp.route("/agregar", methods=["POST"])
def agregar():
    """
    Equivalente a:
    public IActionResult Agregar(int idProducto, string origen)
    """
    id_producto = request.form.get("idProducto", type=int)
    origen = request.form.get("origen", default="", type=str)

    if not id_producto:
        flash("Producto inválido.", "danger")
        # Redirigimos aunque falte info
        if origen == "Tienda":
            return redirect(url_for("tienda.index"))
        else:
            return redirect(url_for("tienda_items.index"))

    cart = get_cart()

    # Buscar el producto por id
    producto = Producto.query.filter_by(id=id_producto).first()
    if producto:
        # 1) ITEM (IdCategoria == 3)
        if producto.id_categoria == 3:
            # JOIN Producto + Item + Producto (juego origen) + Categoria
            # Ajusta nombres de columnas según tu modelo SQLAlchemy
            item_row = (
                db.session.query(
                    Producto.id.label("producto_id"),
                    Producto.nombre.label("producto_nombre"),
                    Item.rareza.label("item_rareza"),
                    Producto.precio.label("producto_precio"),
                    ProductoJuegoOrigen.nombre.label("juego_origen_nombre"),
                    Categoria.nombre.label("categoria_nombre"),
                )
                .join(Item, Producto.id == Item.id_producto)
                .outerjoin(
                    ProductoJuegoOrigen := Producto.alias("producto_juego_origen"),
                    Item.id_juego_origen == ProductoJuegoOrigen.c.id,
                )
                .outerjoin(
                    Categoria := db.aliased(Producto.id_categoria.property.mapper.class_),  # si tienes modelo Categoria aparte, úsalo directamente
                    Producto.id_categoria == Categoria.c.id,
                )
                .filter(Producto.id == id_producto)
                .first()
            )

            # Si te complicas con alias, puedes simplificar:
            #   - Hacer varias queries pequeñas.
            #   - O de momento solo usar Producto + Item sin juego origen/categoría.

            if item_row:
                cart["items"].append(
                    {
                        "producto_id": item_row.producto_id,
                        "producto_nombre": item_row.producto_nombre,
                        "item_rareza": item_row.item_rareza,
                        "producto_precio": float(item_row.producto_precio),
                        "juego_origen_nombre": item_row.juego_origen_nombre,
                        "categoria_nombre": item_row.categoria_nombre,
                    }
                )

        # 2) JUEGO / DLC (IdCategoria == 1 ó 2)
        elif producto.id_categoria in (1, 2):
            # Primero intentar como Juego Base
            juego_row = (
                db.session.query(
                    Producto.id.label("id_producto"),
                    Producto.nombre.label("nombre"),
                    Producto.precio.label("precio"),
                    Desarrolladora.nombre.label("desarrolladora"),
                    Distribuidora.nombre.label("distribuidora"),
                    Genero.nombre.label("genero"),
                    Producto.date_create.label("fecha_creacion"),
                )
                .outerjoin(Juego, Juego.id_producto == Producto.id)
                .outerjoin(Desarrolladora, Desarrolladora.id == Juego.id_desarrolladora)
                .outerjoin(Distribuidora, Distribuidora.id == Juego.id_distribuidora)
                .outerjoin(Genero, Genero.id == Juego.id_genero)
                .filter(Producto.id == id_producto, Producto.id_categoria == 1)
                .first()
            )

            tipo_producto = None
            view_row = None

            if juego_row:
                tipo_producto = "Juego Base"
                view_row = juego_row
            else:
                # Intentar como DLC
                dlc_row = (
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
                    .outerjoin(Desarrolladora, Desarrolladora.id == Dlc.id_desarrolladora)
                    .outerjoin(Distribuidora, Distribuidora.id == Dlc.id_distribuidora)
                    .outerjoin(Genero, Genero.id == Dlc.id_genero)
                    .filter(Producto.id == id_producto, Producto.id_categoria == 2)
                    .first()
                )
                if dlc_row:
                    tipo_producto = "DLC"
                    view_row = dlc_row

            if view_row:
                cart["juegos_y_dlcs"].append(
                    {
                        "tipo_producto": tipo_producto,
                        "id_producto": view_row.id_producto,
                        "nombre": view_row.nombre,
                        "precio": float(view_row.precio),
                        "desarrolladora": view_row.desarrolladora or "Desconocida",
                        "distribuidora": view_row.distribuidora or "Desconocida",
                        "genero": view_row.genero or "Desconocido",
                        "fecha_creacion": view_row.fecha_creacion.isoformat()
                        if view_row.fecha_creacion
                        else None,
                        "clasificacion": "",
                    }
                )

    save_cart(cart)

    # Redirigir según el origen
    if origen == "Tienda":
        return redirect(url_for("tienda.index"))
    else:
        return redirect(url_for("tienda_items.index"))


# ======================= VER CARRITO =======================

@carrito_bp.route("/", methods=["GET"])
def index():
    """
    Equivalente a:
    public IActionResult Index()
    """
    cart = get_cart()

    metodos_pago = MetodoPago.query.all()
    monedas = Moneda.query.all()

    return render_template(
        "carrito/index.html",
        cesta=cart,
        metodos_pago=metodos_pago,
        monedas=monedas,
    )


# ======================= COMPRAR =======================

@carrito_bp.route("/comprar", methods=["POST"])
def comprar():
    """
    Equivalente a:
    public IActionResult Comprar(string metodoPago, string moneda)
    """
    cart = get_cart()

    metodo_pago_id = request.form.get("metodoPago")
    moneda = request.form.get("moneda")

    if not metodo_pago_id or not moneda:
        flash("Debes seleccionar un método de pago y una moneda.", "danger")
        metodos_pago = MetodoPago.query.all()
        monedas = Moneda.query.all()
        return render_template(
            "carrito/index.html",
            cesta=cart,
            metodos_pago=metodos_pago,
            monedas=monedas,
        )

    # Usuario logeado (antes ClaimTypes.NameIdentifier)
    user_id = session.get("user_id")
    if not user_id:
        flash("No se pudo identificar el usuario.", "danger")
        metodos_pago = MetodoPago.query.all()
        monedas = Moneda.query.all()
        return render_template(
            "carrito/index.html",
            cesta=cart,
            metodos_pago=metodos_pago,
            monedas=monedas,
        )

    # Evento activo
    hoy = datetime.now()
    evento_activo = (
        Evento.query.filter(
            Evento.status == True,
            Evento.fecha_inicio <= hoy,
            Evento.fecha_fin >= hoy,
        )
        .first()
    )
    if not evento_activo:
        evento_activo = Evento.query.filter_by(id=1).first()  # evento 'ninguno'

    descuento = evento_activo.descuento if evento_activo else 0

    # Calcular totales
    total_sin_desc = sum(i["producto_precio"] for i in cart["items"]) + sum(
        j["precio"] for j in cart["juegos_y_dlcs"]
    )
    total = total_sin_desc
    if descuento and descuento > 0:
        total = total_sin_desc - (total_sin_desc * descuento / 100)

    # Puntos y cupones
    compras_usuario = Venta.query.filter_by(id_usuario=user_id).count()
    dar_puntos = (compras_usuario + 1) % 2 == 0
    dar_cupon = (compras_usuario + 1) % 5 == 0

    puntos_otorgados = 0
    cupon_otorgado = None

    bolsa = BolsaPunto.query.filter_by(id_usuario=user_id).first()
    if not bolsa:
        bolsa = BolsaPunto(
            id_usuario=user_id,
            puntos=0,
        )
        db.session.add(bolsa)
        db.session.commit()

    # Método de pago y pago con puntos
    metodo_pago_obj = MetodoPago.query.filter_by(id=int(metodo_pago_id)).first()
    pago_con_puntos = (
        metodo_pago_obj is not None
        and metodo_pago_obj.nombre.lower().find("punto") != -1
    )

    if pago_con_puntos:
        if bolsa.puntos is None or bolsa.puntos < int(total + 0.9999):
            flash("No tienes suficientes puntos para realizar la compra.", "danger")
            metodos_pago = MetodoPago.query.all()
            monedas = Moneda.query.all()
            return render_template(
                "carrito/index.html",
                cesta=cart,
                metodos_pago=metodos_pago,
                monedas=monedas,
            )
        bolsa.puntos -= int(total + 0.9999)
        db.session.commit()

    # Otorgar puntos / cupón si corresponde (y no pagó con puntos)
    if dar_puntos and not pago_con_puntos:
        puntos_otorgados = _random.randint(10, 50)
        bolsa.puntos = (bolsa.puntos or 0) + puntos_otorgados
        db.session.commit()

    if dar_cupon and not pago_con_puntos:
        cupon_otorgado = Cupon(
            codigo=f"CPN-{str(uuid.uuid4())[:8].upper()}",
            id_usuario=user_id,
            descuento=float(_random.randint(5, 20)),
            descuento_tipo="porcentaje",
        )
        db.session.add(cupon_otorgado)
        db.session.commit()

    # Crear venta primero
    venta = Venta(
        id_usuario=user_id,
        id_metodo_pago=int(metodo_pago_id),
        id_moneda=1,
        numero_transaccion=str(uuid.uuid4()),
        total=float(total),
        descuento_aplicado=float(total_sin_desc - total) if total < total_sin_desc else 0,
        status=True,
    )
    db.session.add(venta)
    db.session.commit()

    # Crear factura asociada a la venta
    factura = Factura(
        id_venta=venta.id,
        numero_factura=f"FAC-{str(uuid.uuid4())[:8].upper()}",
        monto_total=float(total),
    )
    db.session.add(factura)
    db.session.commit()


    # Crear detalles de venta para items
    for item in cart["items"]:
        detalle = DetalleVenta(
            id_venta=venta.id,
            id_producto=item["producto_id"],
            cantidad=1,
            precio_unitario=float(item["producto_precio"]),
        )
        db.session.add(detalle)


    # Crear detalles de venta para juegos y dlcs
    for prod in cart["juegos_y_dlcs"]:
        detalle = DetalleVenta(
            id_venta=venta.id,
            id_producto=prod["id_producto"],
            cantidad=1,
            precio_unitario=float(prod["precio"]),
        )
        db.session.add(detalle)

    db.session.commit()

    # Limpiar cesta
    save_cart({"items": [], "juegos_y_dlcs": []})

    # Recibo para la vista (JSON-like)
    productos = []
    productos.extend(
        {
            "Tipo": "Item",
            "Nombre": i["producto_nombre"],
            "PrecioUnitario": i["producto_precio"],
        }
        for i in cart["items"]
    )
    productos.extend(
        {
            "Tipo": j["tipo_producto"],
            "Nombre": j["nombre"],
            "PrecioUnitario": j["precio"],
        }
        for j in cart["juegos_y_dlcs"]
    )

    recibo = {
        "Productos": productos,
        "MetodoPago": metodo_pago_obj.nombre if metodo_pago_obj else None,
        "Moneda": moneda,
        "TotalSinDescuento": float(total_sin_desc),
        "DescuentoEvento": descuento,
        "TotalFinal": float(total),
        "PuntosOtorgados": puntos_otorgados,
        "CuponOtorgado": cupon_otorgado.nombre if cupon_otorgado else None,
    }

    # En lugar de ViewBag.ReciboJson, se lo pasamos al template
    return render_template("carrito/recibo.html", recibo=recibo)
