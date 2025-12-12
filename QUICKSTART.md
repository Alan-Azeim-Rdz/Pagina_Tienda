# Inicio Rápido - Steam OG

## 🚀 3 Pasos para Empezar

### 1️⃣ Instalación (primera vez)

```bash
# PowerShell
.\setup.ps1

# O CMD
setup.bat
```

### 2️⃣ Configuración (necesario)

Edita el archivo `.env`:

```env
DATABASE_URI=mssql+pyodbc:///?odbc_connect=Driver={ODBC Driver 17 for SQL Server};Server=LUX_ALAN\\SQLEXPRESS;Database=STEAM_OG;Trusted_Connection=True;MultipleActiveResultSets=true;TrustServerCertificate=True;
SECRET_KEY=cambia_esto_por_algo_seguro
FLASK_ENV=development
FLASK_DEBUG=True
```

> **Importante:** Si tu servidor SQL es diferente, actualiza el `DATABASE_URI`

### 3️⃣ Ejecución

```bash
# Activar entorno
.\venv\Scripts\Activate.ps1

# Ejecutar app
python app.py
```

Abre el navegador en: **http://localhost:5000**

---

## 📋 Checklist Previo

- [ ] Python 3.8+ instalado
- [ ] SQL Server con base de datos `STEAM_OG` creada
- [ ] ODBC Driver 17 instalado
- [ ] Archivo `.env` configurado
- [ ] SQL Server estaba ejecutándose

---

## 🎯 Características Principales

| Función | URL | Estado |
|---------|-----|--------|
| Inicio | `/` | ✅ |
| Tienda | `/tienda` | ✅ |
| Carrito | `/carrito` | ✅ |
| Biblioteca | `/biblioteca` | ✅ |
| Amigos | `/amigos` | ✅ |
| Perfil | `/perfil` | ✅ |

---

## 📖 Documentación

- **INSTALL.md** - Guía completa de instalación
- **README.md** - Descripción general del proyecto
- **config.py** - Configuración de la aplicación

---

## 🆘 ¿Problemas?

### Error de conexión a BD
```
✓ Verifica SQL Server está ejecutándose
✓ Comprueba .env con servidor correcto
✓ Confirma ODBC Driver 17 instalado
```

### Error de módulos faltantes
```bash
pip install -r requirements.txt
```

### Puerto 5000 en uso
Edita `app.py`:
```python
app.run(debug=True, port=5001)
```

---

**¡Listo para comenzar!** 🎮
