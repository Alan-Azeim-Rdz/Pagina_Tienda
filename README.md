# Steam OG - Tienda de Videojuegos

Sistema web para una tienda virtual de videojuegos, DLCs e items, similar a Steam. Desarrollado con Flask y SQL Server.

## 📋 Requisitos

- Python 3.8+
- SQL Server (SQLEXPRESS o superior)
- ODBC Driver 17 for SQL Server

## 🚀 Instalación y Configuración

### 1. Crear el Entorno Virtual

```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto con tu configuración:

```env
DATABASE_URI=mssql+pyodbc:///?odbc_connect=Driver={ODBC Driver 17 for SQL Server};Server=LUX_ALAN\\SQLEXPRESS;Database=STEAM_OG;Trusted_Connection=True;MultipleActiveResultSets=true;TrustServerCertificate=True;
SECRET_KEY=tu_clave_secreta_muy_segura
FLASK_ENV=development
FLASK_DEBUG=True
```

**Base de Datos Configurada:**
- **Servidor:** LUX_ALAN\SQLEXPRESS
- **Base de Datos:** STEAM_OG
- **Autenticación:** Windows (Trusted Connection)

### 4. Crear Tablas en la Base de Datos

Las tablas se crean automáticamente la primera vez que ejecutas la aplicación:

```bash
python app.py
```

## 📁 Estructura del Proyecto

```
Pagina_Tienda/
├── app.py                      # Aplicación Flask principal
├── config.py                   # Configuración de Flask
├── models.py                   # Modelos SQLAlchemy
├── requirements.txt            # Dependencias Python
├── .env                        # Variables de entorno
├── controller/                 # Controllers (Blueprints)
│   ├── account_controller.py   # Login, Registro
│   ├── tienda_controller.py    # Tienda de productos
│   ├── carrito_controller.py   # Carrito de compras
│   ├── biblioteca_controller.py # Biblioteca del usuario
│   ├── amigos_controller.py    # Sistema de amigos
│   ├── usuarios_controller.py  # Búsqueda de usuarios
│   ├── inventario_controller.py # Inventario de items
│   ├── tienda_items_controller.py # Tienda de items
│   ├── home_controller.py      # Página de inicio
│   └── __init__.py
├── models/                     # ViewModels
│   ├── viewmodels.py          # Modelos para vistas
│   └── __init__.py
└── templates/                  # Plantillas HTML
    ├── layout.html             # Layout base
    ├── account/
    ├── home/
    ├── tienda/
    ├── carrito/
    ├── biblioteca/
    ├── amigos/
    ├── usuarios/
    ├── inventario/
    └── tiendaitems/
```

## 🔐 Autenticación

La aplicación utiliza Flask-Login con SQLAlchemy para gestionar:
- Registro de usuarios
- Inicio de sesión
- Sesiones de usuario
- Roles de usuario

## 🗄️ Modelos de Base de Datos

### Entidades Principales

- **Usuario** - Información de cuenta
- **Producto** - Juegos, DLCs, Items
- **Venta** - Transacciones
- **Biblioteca** - Productos comprados por usuario
- **Amigo** - Relaciones entre usuarios
- **Carrito** - Almacenado en sesión (session)

## 🎮 Funcionalidades

- ✅ Registro e inicio de sesión
- ✅ Tienda de juegos y DLCs
- ✅ Carrito de compras
- ✅ Biblioteca personal
- ✅ Sistema de amigos
- ✅ Inventario de items
- ✅ Búsqueda y filtros
- ✅ Generación de facturas

## 🔧 Comandos Útiles

```bash
# Ejecutar la aplicación
python app.py

# Con variables de entorno
python -m flask run

# Modo debug
flask run --debug

# Ver errores en tiempo real
flask shell
```

## 🐛 Troubleshooting

### Error: "pyodbc.OperationalError"
- Verifica que SQL Server esté ejecutándose
- Confirma que ODBC Driver 17 está instalado
- Valida la cadena de conexión en `.env`

### Error: "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### Tablas no se crean
- Verifica permisos en SQL Server
- Asegúrate de que la base de datos STEAM_OG existe
- Elimina el archivo `app.db` si existe

## 📚 Tecnologías Utilizadas

- **Backend:** Flask 3.0.0
- **ORM:** SQLAlchemy 2.0.23
- **Autenticación:** Flask-Login 0.6.3
- **Base de Datos:** SQL Server
- **Frontend:** Bootstrap 5.3.0
- **CSS:** Bootstrap & Custom CSS

## 👥 Contribuidores

Proyecto de demostración para tienda virtual.

## 📝 Licencia

Este proyecto es de uso educativo.

## 🤝 Soporte

Para reportar problemas o sugerencias, contacta al equipo de desarrollo.
