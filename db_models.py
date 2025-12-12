# Re-exportar todo desde models.py
# Este archivo existe porque había conflicto entre models.py (archivo) y models/ (carpeta)
# Ahora que la carpeta está renombrada, este es solo un alias conveniente

from models import (
    db,
    TipoUsuario,
    Pais,
    Estado,
    Ciudad,
    CodigoPostal,
    Direccion,
    Usuario,
    Amigo,
    Categoria,
    Desarrolladora,
    Distribuidora,
    Genero,
    Producto,
    Juego,
    Dlc,
    Item,
    Biblioteca,
    MetodoPago,
    Moneda,
    Venta,
    DetalleVenta,
    Factura,
    Cupon,
    BolsaPunto,
    Evento,
)

__all__ = [
    'db',
    'Usuario', 'TipoUsuario', 'Pais', 'Estado', 'Ciudad', 'CodigoPostal', 'Direccion',
    'Amigo', 'Categoria', 'Desarrolladora', 'Distribuidora', 'Genero',
    'Producto', 'Juego', 'Dlc', 'Item', 'Biblioteca',
    'MetodoPago', 'Moneda', 'Venta', 'DetalleVenta', 'Factura',
    'Cupon', 'BolsaPunto', 'Evento'
]
