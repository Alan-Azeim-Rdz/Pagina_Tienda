# Guía de Instalación - Steam OG

## ⚙️ Requisitos Previos

Antes de comenzar, asegúrate de tener instalado:

1. **Python 3.8+** - [Descargar](https://www.python.org/downloads/)
   - Asegúrate de marcar "Add Python to PATH" durante la instalación

2. **SQL Server Express** - [Descargar](https://www.microsoft.com/es-es/sql-server/sql-server-editions-express)
   - La aplicación está configurada para: `LUX_ALAN\SQLEXPRESS`
   - Si tu instancia es diferente, actualiza el archivo `.env`

3. **ODBC Driver 17 for SQL Server** - [Descargar](https://learn.microsoft.com/es-es/sql/connect/odbc/download-odbc-driver-for-sql-server)

## 📦 Instalación Rápida (Recomendado)

### En Windows PowerShell o CMD:

```bash
# 1. Navega a la carpeta del proyecto
cd C:\Users\1gren\Documents\Pagina_Tienda

# 2. Ejecuta el script de setup (PowerShell)
.\setup.ps1

# O en CMD:
setup.bat
```

**Esto automáticamente:**
- Crea un entorno virtual
- Instala todas las dependencias
- Verifica la estructura del proyecto

## 🔧 Instalación Manual

Si prefieres hacer los pasos manualmente:

### Paso 1: Crear Entorno Virtual

```bash
python -m venv venv

# Activar (PowerShell)
.\venv\Scripts\Activate.ps1

# O en CMD
venv\Scripts\activate.bat
```

### Paso 2: Instalar Dependencias

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Paso 3: Configurar Variables de Entorno

Abre el archivo `.env` y ajusta si es necesario:

```env
DATABASE_URI=mssql+pyodbc:///?odbc_connect=Driver={ODBC Driver 17 for SQL Server};Server=LUX_ALAN\\SQLEXPRESS;Database=STEAM_OG;Trusted_Connection=True;MultipleActiveResultSets=true;TrustServerCertificate=True;
SECRET_KEY=tu_clave_secreta_muy_segura
FLASK_ENV=development
FLASK_DEBUG=True
```

### Paso 4: Crear la Base de Datos (Opcional)

Si la base de datos `STEAM_OG` no existe, créala en SQL Server:

```sql
CREATE DATABASE STEAM_OG;
GO
```

### Paso 5: Ejecutar la Aplicación

```bash
python app.py
```

La aplicación estará disponible en: `http://localhost:5000`

## 🚀 Arranque Rápido Posterior

Después de la instalación inicial, solo necesitas:

```bash
# Activar entorno virtual
.\venv\Scripts\Activate.ps1

# Ejecutar la app
python app.py
```

## 📊 Verificar Estructura

Para verificar que todo está instalado correctamente:

```bash
python check_structure.py
```

Debería mostrar:
```
✓ app.py
✓ config.py
✓ models.py
✓ requirements.txt
✓ .env
✓ README.md
✓ controller/
✓ models/
✓ templates/
```

## 🔑 Conexión a Base de Datos

### Verificar Conexión

1. Abre SQL Server Management Studio
2. Conéctate a: `LUX_ALAN\SQLEXPRESS`
3. Deberías ver la base de datos `STEAM_OG`

Si tienes problemas, verifica:

- ✓ SQL Server está ejecutándose
- ✓ La instancia es `LUX_ALAN\SQLEXPRESS` (si es diferente, actualiza `.env`)
- ✓ ODBC Driver 17 está instalado
- ✓ Tienes permiso en SQL Server

## 🐛 Solución de Problemas

### "ModuleNotFoundError: No module named 'flask'"

```bash
pip install -r requirements.txt
```

### "pyodbc.OperationalError" o conexión rechazada

1. Verifica que SQL Server está corriendo
2. Comprueba el nombre de servidor: `LUX_ALAN\SQLEXPRESS`
3. Confirma que ODBC Driver 17 está instalado
4. Intenta conectar con SQL Server Management Studio manualmente

### "FileNotFoundError: [Errno 2] No such file or directory: '.env'"

El archivo `.env` ya debería existir. Si no:

```bash
# Copia el archivo de ejemplo
copy .env.example .env

# O créalo manualmente con:
notepad .env
```

### Puerto 5000 ya está en uso

Cambia el puerto en `app.py`:

```python
if __name__ == "__main__":
    app.run(debug=True, port=5001)  # Cambia 5001 por otro puerto
```

## 📝 Estructura de Carpetas Esperada

```
Pagina_Tienda/
├── venv/                       # Entorno virtual (creado automáticamente)
├── app.py                      # Aplicación principal
├── config.py                   # Configuración
├── models.py                   # Modelos de BD
├── .env                        # Variables de entorno
├── requirements.txt            # Dependencias
├── README.md                   # Este archivo
├── setup.ps1                   # Script de instalación (PowerShell)
├── setup.bat                   # Script de instalación (CMD)
├── check_structure.py          # Verificador de estructura
├── controller/                 # Controllers
├── models/                     # ViewModels
└── templates/                  # Plantillas HTML
```

## ✅ Prueba de Funcionamiento

Una vez iniciada la aplicación:

1. Abre el navegador: `http://localhost:5000`
2. Deberías ver la página de inicio
3. Intenta registrarte o iniciar sesión
4. Explora las diferentes secciones

## 📞 Soporte

Si tienes problemas:

1. Revisa el archivo `README.md` en la raíz del proyecto
2. Comprueba los logs en la terminal donde ejecutas `python app.py`
3. Verifica que todos los requisitos previos están instalados
4. Asegúrate de que SQL Server está corriendo

¡Que disfrutes usando Steam OG! 🎮
