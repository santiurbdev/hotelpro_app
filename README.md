# 🏨 HotelPro — README (US / ES)

## 🇺🇸 English Version (US)

**HotelPro** is a desktop hotel management system built in **Python** with a **Tkinter** graphical user interface (`ttk.Notebook`), following the **Model-View-Controller (MVC)** architecture and backed by **MySQL** using **stored procedures**, **triggers**, and environment-based configuration.

### ✨ Key Features
- **Secure Login & Role-Based Access:** Login screen (`login_window.py`) with passwords hashed using `hashlib.pbkdf2_hmac('sha256', ...)` (random 16-byte salt + hundreds of thousands of iterations). Two roles: **admin** (full access, including "Usuarios" and "Auditoría" tabs) and **operador** (only operational tabs).
- **Tkinter Desktop GUI:** Tabbed workspace (`Hoteles`, `Clientes`, `Empleados`, `Habitaciones`, `Reservas`, `Check-in / Out`, `Servicios`, `Eventos`, `Salones`, `Estadísticas`, `Usuarios`, `Auditoría`) with live MySQL connection status, status bar, and light/dark theme toggle.
- **Transactional Master-Detail Operation:** "Registrar Consumo (Maestro / Detalle)" window (`consumo_maestro_detalle_view.py`) with header (client, room, employee, date, observations) and detail table (services, quantity, unit price, subtotal). Unit prices are pulled from the database (`servicio_adicional.precio`). Totals (subtotal, tax, total) are calculated in the **Model** (`consumo_maestro_detalle_model.py`). Saving is **atomic**: header, detail lines, and effects are inserted in a single transaction (`DatabaseConnector.execute_in_transaction`). If any part fails (e.g., insufficient capacity), a **ROLLBACK** is executed and the user receives an error message.
- **PDF & Excel Export:** 
  - **PDF** (`utils/export_reports.py` → `generar_pdf_factura`): includes logo, invoice data (client name, room number, employee name resolved via additional SPs), detail table, and totals.
  - **Excel** (`generar_excel_consumos`): listing of operations filtered by date range, bold header row, currency-formatted columns, and a **TOTAL GENERAL** row.
  - Both use `filedialog.asksaveasfilename` so the user chooses where to save.
- **Date-Range Filter & Master List:** In the Master-Detail window, the "Facturas Registradas (Maestro)" table supports filtering by date range (`tkcalendar.DateEntry`) and displaying the selected invoice's detail. Both the table and the Excel export respect the filter.
- **Audit Trail (Bitácora):** 
  - **Table `auditoria`** (in `sql/01_schema.sql`) and **30 triggers** (INSERT, UPDATE, DELETE for 10 main tables: `hotel`, `cliente`, `empleado`, `habitacion`, `reserva`, `checkin_checkout`, `evento`, `salon`, `servicio_adicional`, `consumo_maestro`) in `sql/03_routines_views.sql`.
  - Triggers use `@id_usuario_actual` (set from Python on login via `DatabaseConnector.set_current_user`) and store `datos_antes` / `datos_despues` with key fields.
  - **Auditoría tab** (`views/gui/auditoria_view.py`, admin-only) shows the last 100 records with a horizontal scrollbar.
- **Statistics Chart (Matplotlib):** "Estadísticas" tab (`views/gui/estadisticas_view.py`) with a bar chart of total consumptions per month, fed by `sp_ConsumosPorMes`. Includes value labels, currency-formatted Y-axis, and theme support.
- **MVC Architecture:** Clear separation between data access (`models/`), controllers (`controllers/`), and views (`views/gui/`).
- **Stored Procedure Driven:** CRUD modules use MySQL stored procedures, dynamic FK combos, and reusable tab components (`BaseCrudTab`).
- **Portable Configuration:** Uses `python-dotenv` and `.env.example` so credentials stay out of version control.

### 📁 Project Structure
- `assets/images/` — Icons and image assets (`hotelpro.ico`, employee photos, etc.)
- `assets/screenshots/` — Screenshots for the README
- `controllers/` — Application and GUI controllers (`BaseGuiController`, `ConsumoMaestroDetalleController`, `ServicioAdicionalController`, `AuditoriaController`, `EstadisticasController`, `UsuarioController`, etc.)
- `models/` — Data access layer (`DatabaseConnector`, `ConsumoMaestroDetalleModel`, `ServicioAdicionalModel`, `AuditoriaModel`, `EstadisticasModel`, `UsuarioModel`, etc.)
- `views/gui/` — Tkinter views (`main_view.py` → `HotelProApp`, `BaseCrudTab`, `login_window.py`, `consumo_maestro_detalle_view.py`, `servicio_adicional_view.py`, `auditoria_view.py`, `estadisticas_view.py`, and one view per entity tab)
- `utils/` — `security.py` (PBKDF2 hashing), `export_reports.py` (PDF/Excel), validators, etc.
- `sql/` — `01_schema.sql` (tables + audit table), `02_seed_data.sql` (seed data for 17 tables), `03_routines_views.sql` (stored procedures + triggers)
- `.env.example` — Environment variable template
- `config.py` — Loads environment variables and builds `DB_CONFIG`
- `main.py` — Entry point: creates hidden app, shows login, calls `set_current_user` on success
- `seed_users.py` — Script to seed test users for each role
- `requirements.txt` — Python dependencies (includes `matplotlib`, `openpyxl`, `reportlab`, `tkcalendar`, `pillow`, `mysql-connector-python`, `python-dotenv`)

### 🛠️ Tech Stack
- **Language:** Python 3
- **GUI:** `tkinter` / `ttk` + `Pillow` (`PIL`) + `tkcalendar`
- **Database:** MySQL (stored procedures, triggers, foreign keys)
- **Reports:** `reportlab` (PDF), `openpyxl` (Excel)
- **Charting:** `matplotlib`
- **Security:** `hashlib.pbkdf2_hmac` + `os.urandom` (salt)
- **Connector & Config:** `mysql-connector-python`, `python-dotenv`
- **IDE / Tools:** PyCharm, DataGrip, Git & GitHub

### 🚀 Getting Started
1. **Clone & Enter:** `git clone <your-repository-url>` and `cd hotelpro`
2. **Virtual Environment:** `python -m venv .venv` and activate it (`.venv\Scripts\activate` on Windows; `source .venv/bin/activate` on macOS/Linux)
3. **Install Dependencies:** `pip install -r requirements.txt`
4. **Environment Variables:** Copy `.env.example` to `.env` and set your local MySQL credentials
5. **Initialize Database:** Run `sql/01_schema.sql`, then `sql/02_seed_data.sql`, then `sql/03_routines_views.sql`
6. **Seed Users (optional):** `python seed_users.py` (or run the INSERT statements included in the SQL scripts)
7. **Run App:** `python main.py`

### 🔑 Test Users
- **admin** / `Admin1234` → role `admin` (full access)
- **operador** / `Operador123*` → role `operador` (operational tabs only)

### 🔒 Security & Version Control
- Passwords are never stored in plain text; they use **PBKDF2-HMAC-SHA256** with a random 16-byte salt and a high iteration count.
- Real credentials live in `.env`, excluded via `.gitignore`.
- Virtual environments (`.venv/`), IDE metadata (`.idea/`), and Python cache files (`__pycache__/`, `*.pyc`) are ignored.

### 📸 Screenshots

![Main Window](assets/screenshots/main_window.png)
*Main window of HotelPro with tabs and data table.*

![Master-Detail](assets/screenshots/master_detail.png)
*Master-Detail consumption window with detail and totals.*

![Export Options](assets/screenshots/export_options.png)
*Export options (PDF and Excel) inside the Master-Detail window.*

### 👤 Author
- **Name:** Santiago Uribe Restrepo
- **Role:** Backend Software Analysis and Programming Student

---

## 🇪🇸 Versión en Español (ES)

**HotelPro** es un sistema de gestión hotelera de escritorio desarrollado en **Python** con interfaz gráfica en **Tkinter** (`ttk.Notebook`), bajo la arquitectura **Modelo-Vista-Controlador (MVC)**, conectado a **MySQL** mediante **procedimientos almacenados**, **triggers** y configuración por variables de entorno.

### ✨ Características Principales
- **Inicio de Sesión y Roles:** Pantalla de login (`login_window.py`) con contraseñas cifradas usando `hashlib.pbkdf2_hmac('sha256', ...)` (sal aleatoria de 16 bytes + cientos de miles de iteraciones). Dos roles: **admin** (acceso total, incluye pestañas "Usuarios" y "Auditoría") y **operador** (solo pestañas operativas).
- **Interfaz Gráfica en Tkinter:** Ventana con pestañas (`Hoteles`, `Clientes`, `Empleados`, `Habitaciones`, `Reservas`, `Check-in / Out`, `Servicios`, `Eventos`, `Salones`, `Estadísticas`, `Usuarios`, `Auditoría`), indicador de conexión a MySQL, barra de estado y cambio entre modo claro y oscuro.
- **Operación Transaccional Maestro-Detalle:** Ventana "Registrar Consumo (Maestro / Detalle)" (`consumo_maestro_detalle_view.py`) con encabezado (cliente, habitación, empleado, fecha, observaciones) y tabla de detalle (servicios, cantidad, precio unitario, subtotal). Los precios unitarios se traen de la BD (`servicio_adicional.precio`). Los totales (subtotal, impuesto, total) se calculan en el **Modelo** (`consumo_maestro_detalle_model.py`). Al guardar, el encabezado, las líneas de detalle y los efectos se registran en una **sola transacción** (`DatabaseConnector.execute_in_transaction`). Si algo falla (ej. capacidad insuficiente), se ejecuta **ROLLBACK** y el usuario recibe un mensaje de error.
- **Exportación a PDF y Excel:** 
  - **PDF** (`utils/export_reports.py` → `generar_pdf_factura`): incluye logo, datos de la factura (nombre del cliente, número de habitación, nombre del empleado resueltos con SPs adicionales), tabla de detalle y totales.
  - **Excel** (`generar_excel_consumos`): listado de operaciones filtrado por rango de fechas, fila de encabezados en negrita, columnas con formato de moneda y fila **TOTAL GENERAL**.
  - Ambos usan `filedialog.asksaveasfilename` para que el usuario elija dónde guardar.
- **Filtro por Rango de Fechas y Listado Maestro:** En la ventana Maestro-Detalle, la tabla "Facturas Registradas (Maestro)" permite filtrar por rango de fechas (`tkcalendar.DateEntry`) y mostrar el detalle de la factura seleccionada. Tanto la tabla como la exportación a Excel respetan el filtro.
- **Bitácora de Auditoría:** 
  - **Tabla `auditoria`** (en `sql/01_schema.sql`) y **30 triggers** (INSERT, UPDATE, DELETE para 10 tablas principales: `hotel`, `cliente`, `empleado`, `habitacion`, `reserva`, `checkin_checkout`, `evento`, `salon`, `servicio_adicional`, `consumo_maestro`) en `sql/03_routines_views.sql`.
  - Los triggers usan `@id_usuario_actual` (establecido desde Python al iniciar sesión con `DatabaseConnector.set_current_user`) y guardan `datos_antes` / `datos_despues` con los campos clave.
  - **Pestaña Auditoría** (`views/gui/auditoria_view.py`, solo admin) muestra los últimos 100 registros con barra de scroll horizontal.
- **Gráfico Estadístico (Matplotlib):** Pestaña "Estadísticas" (`views/gui/estadisticas_view.py`) con gráfico de barras de consumos totales por mes, alimentado por `sp_ConsumosPorMes`. Incluye etiquetas de valor, eje Y con formato de moneda y soporte de tema.
- **Arquitectura MVC:** Separación clara entre acceso a datos (`models/`), controladores (`controllers/`) y vistas (`views/gui/`).
- **Basado en Procedimientos Almacenados:** Los módulos CRUD usan stored procedures de MySQL, combos dinámicos de llaves foráneas y pestañas reutilizables (`BaseCrudTab`).
- **Configuración Portable:** Emplea `python-dotenv` y `.env.example` para mantener las credenciales fuera del control de versiones.

### 📁 Estructura del Proyecto
- `assets/images/` — Íconos y recursos gráficos (`hotelpro.ico`, fotos de empleados, etc.)
- `assets/screenshots/` — Capturas de pantalla para el README
- `controllers/` — Controladores de aplicación e interfaz (`BaseGuiController`, `ConsumoMaestroDetalleController`, `ServicioAdicionalController`, `AuditoriaController`, `EstadisticasController`, `UsuarioController`, etc.)
- `models/` — Capa de acceso a datos (`DatabaseConnector`, `ConsumoMaestroDetalleModel`, `ServicioAdicionalModel`, `AuditoriaModel`, `EstadisticasModel`, `UsuarioModel`, etc.)
- `views/gui/` — Vistas de Tkinter (`main_view.py` → `HotelProApp`, `BaseCrudTab`, `login_window.py`, `consumo_maestro_detalle_view.py`, `servicio_adicional_view.py`, `auditoria_view.py`, `estadisticas_view.py`, y una vista por cada pestaña de entidad)
- `utils/` — `security.py` (hashing PBKDF2), `export_reports.py` (PDF/Excel), validadores, etc.
- `sql/` — `01_schema.sql` (tablas + tabla auditoría), `02_seed_data.sql` (datos semilla para 17 tablas), `03_routines_views.sql` (procedimientos almacenados + triggers)
- `.env.example` — Plantilla de variables de entorno
- `config.py` — Carga variables de entorno y expone `DB_CONFIG`
- `main.py` — Punto de entrada: crea la app oculta, muestra login, llama a `set_current_user` al éxito
- `seed_users.py` — Script para crear usuarios de prueba de cada rol
- `requirements.txt` — Dependencias (incluye `matplotlib`, `openpyxl`, `reportlab`, `tkcalendar`, `pillow`, `mysql-connector-python`, `python-dotenv`)

### 🛠️ Tecnologías Utilizadas
- **Lenguaje:** Python 3
- **Interfaz Gráfica:** `tkinter` / `ttk` + `Pillow` (`PIL`) + `tkcalendar`
- **Base de Datos:** MySQL (procedimientos almacenados, triggers, llaves foráneas)
- **Reportes:** `reportlab` (PDF), `openpyxl` (Excel)
- **Gráficos:** `matplotlib`
- **Seguridad:** `hashlib.pbkdf2_hmac` + `os.urandom` (sal)
- **Conector y Configuración:** `mysql-connector-python`, `python-dotenv`
- **Herramientas:** PyCharm, DataGrip, Git y GitHub

### 🚀 Instalación y Ejecución
1. **Clonar y Entrar:** `git clone <url-de-tu-repositorio>` y `cd hotelpro`
2. **Entorno Virtual:** `python -m venv .venv` y actívalo (`.venv\Scripts\activate` en Windows; `source .venv/bin/activate` en macOS/Linux)
3. **Instalar Dependencias:** `pip install -r requirements.txt`
4. **Variables de Entorno:** Copia `.env.example` como `.env` y completa tus datos locales de conexión a MySQL
5. **Crear Base de Datos:** Ejecuta primero `sql/01_schema.sql`, luego `sql/02_seed_data.sql`, y finalmente `sql/03_routines_views.sql`
6. **Crear Usuarios de Prueba (opcional):** `python seed_users.py` (o ejecuta los INSERT incluidos en los scripts SQL)
7. **Ejecutar App:** `python main.py`

### 🔑 Usuarios de Prueba
- **admin** / `Admin1234` → rol `admin` (acceso total)
- **operador** / `Operador123*` → rol `operador` (solo pestañas operativas)

### 🔒 Seguridad y Control de Versiones
- Las contraseñas nunca se guardan en texto plano; usan **PBKDF2-HMAC-SHA256** con sal aleatoria de 16 bytes y un alto número de iteraciones.
- Las credenciales reales se guardan en `.env`, excluido mediante `.gitignore`.
- El entorno virtual (`.venv/`), la carpeta del IDE (`.idea/`) y los archivos compilados (`__pycache__/`, `*.pyc`) se ignoran.

### 📸 Capturas de Pantalla

![Ventana Principal](assets/screenshots/main_window.png)
*Ventana principal de HotelPro con pestañas y tabla de datos.*

![Maestro-Detalle](assets/screenshots/master_detail.png)
*Ventana de registro de consumo (Maestro-Detalle) con detalle y totales.*

![Opciones de Exportación](assets/screenshots/export_options.png)
*Opciones de exportación (PDF y Excel) dentro de la ventana Maestro-Detalle.*

### 👤 Autor
- **Nombre:** Santiago Uribe Restrepo
- **Rol:** Estudiante de análisis y programación de software Backend