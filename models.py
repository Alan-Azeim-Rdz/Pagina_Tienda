from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy import func

db = SQLAlchemy()


# ==================== TABLAS BASE ====================

class TipoUsuario(db.Model):
    __tablename__ = "tipo_usuario"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False, unique=True)
    descripcion = db.Column(db.String(255))
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    usuarios = db.relationship("Usuario", backref="tipo_usuario", lazy=True)


class Pais(db.Model):
    __tablename__ = "pais"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    codigo = db.Column(db.String(3))
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    estados = db.relationship("Estado", backref="pais", lazy=True)


class Estado(db.Model):
    __tablename__ = "estado"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    id_pais = db.Column(db.Integer, db.ForeignKey("pais.id"), nullable=False)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    ciudades = db.relationship("Ciudad", backref="estado", lazy=True)
    __table_args__ = (db.UniqueConstraint('nombre', 'id_pais', name='uq_estado_pais'),)


class Ciudad(db.Model):
    __tablename__ = "ciudad"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    id_estado = db.Column(db.Integer, db.ForeignKey("estado.id"), nullable=False)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    codigos_postales = db.relationship("CodigoPostal", backref="ciudad", lazy=True)
    __table_args__ = (db.UniqueConstraint('nombre', 'id_estado', name='uq_ciudad_estado'),)


class CodigoPostal(db.Model):
    __tablename__ = "codigo_postal"
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), nullable=False, unique=True)
    id_ciudad = db.Column(db.Integer, db.ForeignKey("ciudad.id"), nullable=False)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)


class Direccion(db.Model):
    __tablename__ = "direccion"
    id = db.Column(db.Integer, primary_key=True)
    calle = db.Column(db.String(255), nullable=False)
    numero = db.Column(db.String(20))
    apartamento = db.Column(db.String(20))
    id_codigo_postal = db.Column(db.Integer, db.ForeignKey("codigo_postal.id"), nullable=False)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    usuarios = db.relationship("Usuario", backref="direccion", lazy=True)
    codigo_postal = db.relationship("CodigoPostal", backref="direcciones")


# ==================== USUARIOS ====================

class Usuario(UserMixin, db.Model):
    __tablename__ = "usuario"
    id = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(100), nullable=False, unique=True)
    email = db.Column(db.String(150), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    nombre = db.Column(db.String(100))
    apellido = db.Column(db.String(100))
    telefono = db.Column(db.String(20))
    id_tipo_usuario = db.Column(db.Integer, db.ForeignKey("tipo_usuario.id"), nullable=False, default=1)
    id_direccion = db.Column(db.Integer, db.ForeignKey("direccion.id"))
    saldo = db.Column(db.Numeric(10, 2), default=0)
    bloqueado = db.Column(db.Boolean, default=False)
    verificado = db.Column(db.Boolean, default=False)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    ventas = db.relationship("Venta", backref="usuario", lazy=True)
    amigos = db.relationship("Amigo", foreign_keys="Amigo.id_usuario", backref="usuario", lazy=True)
    biblioteca = db.relationship("Biblioteca", backref="usuario", lazy=True)
    cupones = db.relationship("Cupon", backref="usuario", lazy=True)
    bolsa_puntos = db.relationship("BolsaPunto", backref="usuario", lazy=True)


class Amigo(db.Model):
    __tablename__ = "amigo"
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    id_amigo = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    estado = db.Column(db.String(20), default="pendiente")  # pendiente, aceptado, rechazado
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    amigo = db.relationship("Usuario", foreign_keys=[id_amigo], backref="amigos_de")


# ==================== PRODUCTOS ====================

class Categoria(db.Model):
    __tablename__ = "categoria"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False, unique=True)
    descripcion = db.Column(db.String(255))
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    productos = db.relationship("Producto", backref="categoria", lazy=True)


class Desarrolladora(db.Model):
    __tablename__ = "desarrolladora"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False, unique=True)
    website = db.Column(db.String(255))
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    juegos = db.relationship("Juego", backref="desarrolladora", lazy=True)


class Distribuidora(db.Model):
    __tablename__ = "distribuidora"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False, unique=True)
    website = db.Column(db.String(255))
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    juegos = db.relationship("Juego", backref="distribuidora", lazy=True)


class Genero(db.Model):
    __tablename__ = "genero"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    descripcion = db.Column(db.String(255))
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    juegos = db.relationship("Juego", backref="genero", lazy=True)


class Producto(db.Model):
    __tablename__ = "producto"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(255), nullable=False)
    descripcion = db.Column(db.Text)
    precio = db.Column(db.Numeric(10, 2), nullable=False)
    id_categoria = db.Column(db.Integer, db.ForeignKey("categoria.id"), nullable=False)
    descuento = db.Column(db.Numeric(5, 2), default=0)
    stock = db.Column(db.Integer, default=0)
    activo = db.Column(db.Boolean, default=True)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    date_update = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones polimórficas (un producto puede ser juego, dlc o item)
    juegos = db.relationship("Juego", backref="producto", lazy=True, uselist=False)
    # Dlc and Item have multiple FKs to Producto (id_producto and id_juego_base / id_juego_origen)
    # Specify the foreign_keys to disambiguate which FK represents the ownership relation
    dlcs = db.relationship(
        "Dlc",
        backref="producto",
        lazy=True,
        uselist=False,
        foreign_keys="Dlc.id_producto",
    )
    items = db.relationship(
        "Item",
        backref="producto",
        lazy=True,
        uselist=False,
        foreign_keys="Item.id_producto",
    )


class Juego(db.Model):
    __tablename__ = "juego"
    id = db.Column(db.Integer, primary_key=True)
    id_producto = db.Column(db.Integer, db.ForeignKey("producto.id"), nullable=False, unique=True)
    id_desarrolladora = db.Column(db.Integer, db.ForeignKey("desarrolladora.id"), nullable=False)
    id_distribuidora = db.Column(db.Integer, db.ForeignKey("distribuidora.id"), nullable=False)
    id_genero = db.Column(db.Integer, db.ForeignKey("genero.id"), nullable=False)
    fecha_lanzamiento = db.Column(db.DateTime)
    calificacion = db.Column(db.Numeric(3, 1), default=0)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)


class Dlc(db.Model):
    __tablename__ = "dlc"
    id = db.Column(db.Integer, primary_key=True)
    id_producto = db.Column(db.Integer, db.ForeignKey("producto.id"), nullable=False, unique=True)
    id_juego_base = db.Column(db.Integer, db.ForeignKey("producto.id"))
    id_genero = db.Column('Id_genero', db.Integer, db.ForeignKey("genero.id"))
    id_desarrolladora = db.Column(db.Integer, db.ForeignKey("desarrolladora.id"), nullable=False)
    id_distribuidora = db.Column(db.Integer, db.ForeignKey("distribuidora.id"), nullable=False)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    juego_base = db.relationship("Producto", foreign_keys=[id_juego_base])


class Item(db.Model):
    __tablename__ = "item"
    id = db.Column(db.Integer, primary_key=True)
    id_producto = db.Column(db.Integer, db.ForeignKey("producto.id"), nullable=False, unique=True)
    id_juego_origen = db.Column(db.Integer, db.ForeignKey("producto.id"))
    rareza = db.Column(db.String(50), default="común")  # común, raro, épico, legendario
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    juego_origen = db.relationship("Producto", foreign_keys=[id_juego_origen])


class Biblioteca(db.Model):
    __tablename__ = "biblioteca"
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    id_producto = db.Column(db.Integer, db.ForeignKey("producto.id"), nullable=False)
    fecha_adquisicion = db.Column(db.DateTime, default=datetime.utcnow)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    producto = db.relationship("Producto")


# ==================== VENTAS Y PAGOS ====================

class MetodoPago(db.Model):
    __tablename__ = "metodo_pago"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    descripcion = db.Column(db.String(255))
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    ventas = db.relationship("Venta", backref="metodo_pago", lazy=True)


class Moneda(db.Model):
    __tablename__ = "moneda"
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(3), nullable=False, unique=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    simbolo = db.Column(db.String(10))
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    ventas = db.relationship("Venta", backref="moneda", lazy=True)


class Venta(db.Model):
    __tablename__ = "venta"
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    id_metodo_pago = db.Column(db.Integer, db.ForeignKey("metodo_pago.id"))
    id_moneda = db.Column(db.Integer, db.ForeignKey("moneda.id"))
    numero_transaccion = db.Column(db.String(100), unique=True)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    descuento_aplicado = db.Column(db.Numeric(10, 2), default=0)
    status = db.Column(db.Boolean, default=False)  # True = completada
    fecha_venta = db.Column(db.DateTime, default=datetime.utcnow)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    detalles = db.relationship("DetalleVenta", backref="venta", lazy=True, cascade="all, delete-orphan")
    factura = db.relationship("Factura", backref="venta", lazy=True, uselist=False)


class DetalleVenta(db.Model):
    __tablename__ = "detalle_venta"
    id = db.Column(db.Integer, primary_key=True)
    id_venta = db.Column(db.Integer, db.ForeignKey("venta.id"), nullable=False)
    id_producto = db.Column(db.Integer, db.ForeignKey("producto.id"), nullable=False)
    cantidad = db.Column(db.Integer, default=1)
    precio_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    producto = db.relationship("Producto")


class Factura(db.Model):
    __tablename__ = "factura"
    id = db.Column(db.Integer, primary_key=True)
    id_venta = db.Column(db.Integer, db.ForeignKey("venta.id"), nullable=False, unique=True)
    numero_factura = db.Column(db.String(50), unique=True)
    fecha_emision = db.Column(db.DateTime, default=datetime.utcnow)
    monto_total = db.Column(db.Numeric(10, 2), nullable=False)
    ruta_archivo = db.Column(db.String(255))
    date_create = db.Column(db.DateTime, default=datetime.utcnow)


class Cupon(db.Model):
    __tablename__ = "cupon"
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), nullable=False, unique=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey("usuario.id"))
    descuento = db.Column(db.Numeric(5, 2), nullable=False)
    descuento_tipo = db.Column(db.String(10), default="porcentaje")  # porcentaje, fijo
    fecha_expiracion = db.Column(db.DateTime)
    usado = db.Column(db.Boolean, default=False)
    fecha_uso = db.Column(db.DateTime)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)


class BolsaPunto(db.Model):
    __tablename__ = "bolsa_punto"
    id = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    puntos = db.Column(db.Integer, default=0)
    puntos_gastados = db.Column(db.Integer, default=0)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
    date_update = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Evento(db.Model):
    __tablename__ = "evento"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text)
    fecha_inicio = db.Column(db.DateTime, nullable=False)
    fecha_fin = db.Column(db.DateTime, nullable=False)
    descuento = db.Column(db.Numeric(5, 2), default=0)
    activo = db.Column(db.Boolean, default=True)
    date_create = db.Column(db.DateTime, default=datetime.utcnow)
