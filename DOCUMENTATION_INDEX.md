# 📚 Índice de Documentación - Steam OG

## 🚀 Comienza Aquí

**¿Primera vez?** → Lee [QUICKSTART.md](QUICKSTART.md) (5 minutos)

---

## 📖 Documentación Disponible

### 🎯 Guías de Inicio
| Documento | Tiempo | Contenido |
|-----------|--------|----------|
| [QUICKSTART.md](QUICKSTART.md) | 5 min | 3 pasos para empezar |
| [INSTALL.md](INSTALL.md) | 15 min | Instalación detallada |
| [README.md](README.md) | 10 min | Descripción del proyecto |

### 🔍 Información del Proyecto
| Documento | Contenido |
|-----------|----------|
| [STATUS.md](STATUS.md) | Estado actual, checklist, próximos pasos |
| [CREATION_SUMMARY.md](CREATION_SUMMARY.md) | Qué se creó y estadísticas |
| [TESTING.md](TESTING.md) | Cómo probar la aplicación |

### 💻 Código
| Archivo | Líneas | Descripción |
|---------|--------|-------------|
| `app.py` | 50 | Aplicación Flask principal |
| `config.py` | 30 | Configuración |
| `models.py` | 500+ | 28 modelos SQLAlchemy |
| `models/viewmodels.py` | 80 | ViewModels para vistas |

### 🎮 Controllers
| Controller | Funciones | URL |
|-----------|-----------|-----|
| `home_controller.py` | Inicio, Privacidad, Error | `/`, `/privacy`, `/error` |
| `account_controller.py` | Login, Registro | `/login`, `/register` |
| `tienda_controller.py` | Tienda de juegos | `/tienda` |
| `carrito_controller.py` | Carrito de compras | `/carrito` |
| `biblioteca_controller.py` | Biblioteca de usuario | `/biblioteca` |
| `amigos_controller.py` | Sistema de amigos | `/amigos` |

### 🎨 Plantillas
| Plantilla | Ubicación | Uso |
|-----------|-----------|-----|
| `layout.html` | Base | Layout para todas las páginas |
| `home/index.html` | Inicio | Página principal |
| `account/login.html` | Login | Formulario de inicio |
| `account/register.html` | Registro | Formulario de registro |
| `tienda/index.html` | Tienda | Catálogo de productos |

---

## 🔧 Scripts Útiles

```bash
# Instalación automática (primera vez)
.\setup.ps1                  # PowerShell
setup.bat                    # CMD

# Verificar estructura
python check_structure.py

# Ejecutar aplicación
python app.py

# Activar entorno virtual (después)
.\venv\Scripts\Activate.ps1  # PowerShell
venv\Scripts\activate.bat    # CMD
```

---

## 🗄️ Base de Datos

**Modelos Creados: 28**

### Usuarios & Relaciones
- Usuario (con autenticación)
- TipoUsuario
- Amigo
- Direccion, Pais, Estado, Ciudad, CodigoPostal

### Productos
- Producto (base)
- Juego
- Dlc
- Item
- Categoria, Desarrolladora, Distribuidora, Genero

### Ventas & Pagos
- Venta
- DetalleVenta
- Factura
- MetodoPago, Moneda

### Utilidades
- Biblioteca
- Cupon
- BolsaPunto
- Evento

---

## 🎯 Funcionalidades

### ✅ Implementadas
- ✅ Registro e inicio de sesión
- ✅ Gestión de usuarios
- ✅ Sistema de productos
- ✅ Carrito de compras (sesión)
- ✅ Sistema de amigos
- ✅ Biblioteca personal
- ✅ Estructura de BD completa

### 🔄 En Progreso
- 🔄 Endpoints de compra completos
- 🔄 Validaciones en formularios
- 🔄 Mejoras de UI/UX

### ⏳ Pendiente
- ⏳ Integración de pagos
- ⏳ Generación de facturas
- ⏳ Sistema de puntos
- ⏳ Tests automatizados

---

## 📊 Estructura de Carpetas

```
Pagina_Tienda/
├── Docs/
│   ├── README.md              ← Descripción general
│   ├── QUICKSTART.md          ← Inicio rápido
│   ├── INSTALL.md             ← Instalación
│   ├── STATUS.md              ← Estado del proyecto
│   ├── TESTING.md             ← Pruebas
│   └── CREATION_SUMMARY.md    ← Resumen
│
├── Scripts/
│   ├── setup.ps1              ← Instalación auto (PS)
│   ├── setup.bat              ← Instalación auto (CMD)
│   └── check_structure.py     ← Verificador
│
├── Backend/
│   ├── app.py                 ← Aplicación principal
│   ├── config.py              ← Configuración
│   ├── models.py              ← Modelos BD
│   ├── requirements.txt       ← Dependencias
│   └── controller/            ← Controllers (9)
│
├── Frontend/
│   └── templates/             ← Plantillas HTML
│
└── Config/
    ├── .env                   ← Variablesde entorno
    └── .gitignore             ← Git
```

---

## 🆘 Solución de Problemas

### Problema | Solución
---|---
"ModuleNotFoundError" | `pip install -r requirements.txt`
"OperationalError BD" | Verificar SQL Server, ODBC, .env
"Puerto 5000 en uso" | Editar puerto en `app.py`
"Tabla no existe" | Reiniciar `python app.py`

Más detalles en: [INSTALL.md](INSTALL.md#-solución-de-problemas)

---

## 📞 Contacto & Soporte

- 📋 Abre una issues
- 💬 Consulta la documentación
- 🔍 Ejecuta `check_structure.py`
- 📝 Revisa los logs en terminal

---

## 📈 Roadmap

**v1.0** ✅ Estructura base completada
**v1.1** 🔄 En desarrollo - Endpoints completos
**v1.2** ⏳ Planeado - UI/UX mejorada
**v2.0** ⏳ Futuro - Integración de pagos

---

## 🎓 Aprende Más

### Tecnologías
- [Flask](https://flask.palletsprojects.com/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [Flask-Login](https://flask-login.readthedocs.io/)
- [Bootstrap 5](https://getbootstrap.com/)

### Videos Recomendados
- Flask Basics
- SQLAlchemy Tutorial
- Bootstrap 5 Course

---

## 📝 Checklist de Configuración

- [ ] Python 3.8+ instalado
- [ ] SQL Server corriendo
- [ ] ODBC Driver 17 instalado
- [ ] Ejecuté `setup.ps1` o `setup.bat`
- [ ] Configuré `.env`
- [ ] Ejecuté `python app.py`
- [ ] Abrí `http://localhost:5000`

---

## 🎉 ¿Listo?

**Empieza aquí:** [QUICKSTART.md](QUICKSTART.md)

**O aprende más:** [INSTALL.md](INSTALL.md)

---

*Documentación versión 1.0 - Diciembre 2024*
*Índice de navegación centralizado*
