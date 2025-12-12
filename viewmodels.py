from datetime import datetime
from typing import Optional


class ViewTienda:
    """ViewModel para mostrar productos en tienda"""
    def __init__(
        self,
        tipo_producto: str,
        id_producto: int,
        nombre: str,
        precio: float,
        desarrolladora: str = "",
        distribuidora: str = "",
        genero: str = "",
        fecha_creacion: Optional[datetime] = None,
        rareza: str = "",
        descuento: float = 0,
    ):
        self.tipo_producto = tipo_producto
        self.id_producto = id_producto
        self.nombre = nombre
        self.precio = precio
        self.desarrolladora = desarrolladora
        self.distribuidora = distribuidora
        self.genero = genero
        self.fecha_creacion = fecha_creacion or datetime.utcnow()
        self.rareza = rareza
        self.descuento = descuento
        self.precio_descuento = precio - (precio * descuento / 100) if descuento > 0 else precio


class ViewCarrito:
    """ViewModel para items del carrito"""
    def __init__(
        self,
        id_producto: int,
        nombre: str,
        precio: float,
        cantidad: int = 1,
        tipo_producto: str = "",
        rareza: str = "",
    ):
        self.id_producto = id_producto
        self.nombre = nombre
        self.precio = precio
        self.cantidad = cantidad
        self.tipo_producto = tipo_producto
        self.rareza = rareza
        self.subtotal = precio * cantidad


class ViewCompra:
    """ViewModel para resumen de compra"""
    def __init__(self):
        self.items = []
        self.subtotal = 0
        self.impuesto = 0
        self.descuento_aplicado = 0
        self.puntos_disponibles = 0
        self.total = 0

    def calcular(self):
        self.subtotal = sum(item.subtotal for item in self.items)
        self.impuesto = self.subtotal * 0.1  # 10% impuesto
        self.total = self.subtotal + self.impuesto - self.descuento_aplicado


class ViewUsuario:
    """ViewModel para información de usuario"""
    def __init__(
        self,
        id: int,
        nombre_usuario: str,
        email: str,
        nombre: str = "",
        apellido: str = "",
        saldo: float = 0,
        puntos: int = 0,
        bloqueado: bool = False,
    ):
        self.id = id
        self.nombre_usuario = nombre_usuario
        self.email = email
        self.nombre = nombre
        self.apellido = apellido
        self.nombre_completo = f"{nombre} {apellido}".strip()
        self.saldo = saldo
        self.puntos = puntos
        self.bloqueado = bloqueado


class ViewBiblioteca:
    """ViewModel para biblioteca de usuario"""
    def __init__(
        self,
        id_producto: int,
        nombre: str,
        tipo_producto: str,
        fecha_adquisicion: datetime,
    ):
        self.id_producto = id_producto
        self.nombre = nombre
        self.tipo_producto = tipo_producto
        self.fecha_adquisicion = fecha_adquisicion
