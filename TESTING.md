# Guía de Pruebas - Steam OG

## 🧪 Pruebas Iniciales

Después de ejecutar `python app.py`, verifica estos puntos:

### 1️⃣ Servidor Activo
- [ ] Abre `http://localhost:5000` en el navegador
- [ ] Deberías ver la página de inicio
- [ ] Sin errores en la terminal

### 2️⃣ Base de Datos
```bash
# En SQL Server Management Studio
SELECT * FROM usuario;  -- Debe estar vacía inicialmente
SELECT * FROM producto;  -- Debe estar vacía inicialmente
SELECT * FROM categoria;  -- Debe estar vacía inicialmente
```

### 3️⃣ Autenticación

#### Registro
- [ ] Click en "Registrarse"
- [ ] Rellena el formulario completo
- [ ] Verifica que el usuario se crea en BD
```sql
SELECT nombre_usuario, email FROM usuario WHERE nombre_usuario = 'tu_usuario';
```

#### Login
- [ ] Usa credenciales recién creadas
- [ ] Debe iniciar sesión correctamente
- [ ] Aparece el nombre de usuario en la navbar

### 4️⃣ Navegación

#### Menú Principal
- [ ] Inicio
- [ ] Tienda
- [ ] Biblioteca (solo si está logeado)
- [ ] Amigos (solo si está logeado)
- [ ] Carrito (solo si está logeado)
- [ ] Perfil (solo si está logeado)
- [ ] Salir (solo si está logeado)

#### Rutas Principales
```
GET  /                          → Inicio
GET  /privacy                   → Privacidad
GET  /error                     → Error (con UUID)

GET  /login                     → Formulario login
POST /login                     → Procesar login
GET  /register                  → Formulario registro
POST /register                  → Procesar registro

GET  /tienda/                   → Tienda
GET  /carrito/                  → Carrito (protegido)
GET  /biblioteca/               → Biblioteca (protegido)
GET  /amigos/                   → Amigos (protegido)
```

---

## 🐛 Pruebas de Error

### Casos que Deberían Funcionar

1. **Login sin usuario**
   - Resultado: Error "Credenciales inválidas"
   - Código: 401

2. **Contraseña incorrecta**
   - Resultado: Error "Credenciales inválidas"
   - Código: 401

3. **Registro con email duplicado**
   - Resultado: Error "Email ya existe"
   - Código: 400

4. **Acceso a ruta protegida sin login**
   - Resultado: Redirecciona a login
   - Código: 302

---

## 📊 Pruebas de Base de Datos

### Verificar Tablas Creadas

```sql
-- Contar tablas
SELECT COUNT(*) as tabla_count 
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'dbo';

-- Listar todas las tablas
SELECT TABLE_NAME 
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'dbo'
ORDER BY TABLE_NAME;
```

Deberías ver ~28 tablas.

### Verificar Datos de Prueba

```sql
-- Usuarios
SELECT id, nombre_usuario, email, date_create FROM usuario;

-- Categorías
SELECT id, nombre FROM categoria;

-- Productos
SELECT id, nombre, precio, id_categoria FROM producto;

-- Ventas
SELECT id, id_usuario, total, status FROM venta;
```

---

## 🔑 Pruebas de Seguridad

### Password Hashing
- [ ] Verifica que las contraseñas NO se guardán en texto plano
```sql
SELECT email, password FROM usuario LIMIT 1;
-- Debe mostrar hash (PBKDF2), no texto plano
```

### Sesiones
- [ ] Cierra sesión y vuelve a hacer login
- [ ] La sesión debe persistir correctamente
- [ ] Al cerrar navegador, sesión se pierde (como esperado)

### CSRF (Futuro)
- Nota: Actualmente no implementado. Agregar tokens CSRF en producción.

---

## ⚡ Pruebas de Performance

### Carga de Página
- [ ] Inicio: < 500ms
- [ ] Tienda con 100 productos: < 1s
- [ ] Login: < 300ms

### Queries en BD
```python
# En Flask shell
from models import db, Usuario, Producto
%timeit Usuario.query.all()
%timeit Producto.query.limit(10).all()
```

---

## 📱 Pruebas Responsive

### Desktop (1920x1080)
- [ ] Navbar se ve bien
- [ ] Layout no se corta
- [ ] Tablas visibles

### Tablet (768x1024)
- [ ] Navbar colapsable funciona
- [ ] Contenido adaptado
- [ ] Sin scroll horizontal

### Mobile (375x667)
- [ ] Hamburger menú visible
- [ ] Botones clickeables
- [ ] Texto legible

---

## 🔍 Checklist Final

### Antes de Producción

- [ ] Base de datos conectada
- [ ] Usuarios pueden registrarse
- [ ] Login funciona
- [ ] Contraseñas hasheadas
- [ ] Sesiones persisten
- [ ] Todas las rutas funcionan
- [ ] Sin errores 500
- [ ] Documentación actualizada
- [ ] .env configurado correctamente
- [ ] SECRET_KEY es fuerte

---

## 📋 Reporte de Pruebas

Usa este template para documentar tus pruebas:

```markdown
## Prueba: [NOMBRE]
- Fecha: [DD/MM/YYYY]
- Navegador: [Chrome/Firefox/Safari]
- SO: [Windows/Mac/Linux]

### Resultados
- [ ] Paso 1: Resultado ✓/✗
- [ ] Paso 2: Resultado ✓/✗
- [ ] Paso 3: Resultado ✓/✗

### Notas
[Describe cualquier problema encontrado]

### Evidencia
[Screenshots si es necesario]
```

---

## 🚀 Siguientes Pruebas

1. **Integración:** Múltiples usuarios simultáneos
2. **Carga:** Stress test con muchas transacciones
3. **Seguridad:** SQL Injection, XSS (luego)
4. **Compatibilidad:** Otros navegadores
5. **Accesibilidad:** Validar WCAG

---

Mantén este archivo actualizado con tus resultados de pruebas.
