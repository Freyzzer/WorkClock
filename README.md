# Sistema de Asistencia con Reconocimiento Facial

## Estructura del proyecto

```
sistema-asistencia/
├── database.sql          # Ejecutar en Supabase (SQL Editor) para crear las tablas
├── requirements.txt       # Dependencias de Python
├── .env.example            # Plantilla de credenciales (copiar a .env)
├── db.py                   # Conexión a Supabase
├── face_utils.py           # Lógica de extracción de vectores faciales
├── main.py                 # Backend (FastAPI) - correr esto primero
├── enroll_client.py         # Script para REGISTRAR un empleado nuevo
└── capture_client.py        # Script para VALIDAR asistencia en tiempo real
```

## Pasos para poner todo en marcha

### 1. Configurar Supabase
1. Entra a tu proyecto de Supabase → **SQL Editor**
2. Copia y ejecuta todo el contenido de `database.sql`
3. Ve a **Project Settings → API** y copia:
   - `Project URL`
   - `service_role key` (¡no la anon key!)

### 2. Configurar variables de entorno
```bash
copy .env.example .env
```
Abre `.env` y pega tu `SUPABASE_URL` y `SUPABASE_KEY`.

### 3. Levantar el backend
```bash
venv\Scripts\activate
uvicorn main:app --reload
```
Debe quedar corriendo en `http://127.0.0.1:8000`. Puedes verificar entrando ahí en el navegador, o a `http://127.0.0.1:8000/docs` para ver la documentación interactiva automática de FastAPI (muy útil para probar los endpoints sin escribir código).

**Si vas a compartir el cliente con alguien en tu misma red (otra PC/laptop):**
Por defecto, `uvicorn` solo acepta conexiones desde la misma máquina. Para que otra persona en tu red WiFi/local se pueda conectar, corre en cambio:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```
Luego necesitas saber la IP de tu PC en la red local. Corre:
```bash
ipconfig
```
Busca la línea `Dirección IPv4` (algo como `192.168.1.XX`). Esa es la IP que la otra persona debe usar en su `.env` como `BACKEND_URL=http://192.168.1.XX:8000`.

**Importante — Firewall de Windows:** la primera vez que corras esto, Windows probablemente te pregunte si permites que Python acepte conexiones entrantes en redes privadas. Debes darle **Permitir acceso**, o el firewall bloqueará las conexiones de la otra PC aunque el backend esté corriendo bien.

### 4. Registrar empleados (enrolamiento)
Con el backend corriendo, en OTRA terminal:
```bash
venv\Scripts\activate
python enroll_client.py
```
Te pedirá el nombre del empleado, abrirá la cámara y capturarás 3 fotos con la tecla ESPACIO. Se envían automáticamente al backend y quedan guardadas en Supabase.

Repite este paso por cada empleado que quieras registrar.

### 5. Validar asistencia (uso diario)
En OTRA terminal (con el backend aún corriendo):
```bash
venv\Scripts\activate
python capture_client.py
```
Se abre la cámara en modo continuo. Cuando detecta un rostro, lo envía al backend, y si coincide con algún empleado registrado, registra automáticamente si es "entrada" o "salida" según su último movimiento del día.

### 4. Usar la interfaz con botones (recomendado)
En vez de correr `enroll_client.py` y `capture_client.py` por separado, puedes usar la interfaz gráfica que los combina:
```bash
venv\Scripts\activate
python gui_app.py
```
Se abre una ventana con dos botones: **Registrar Empleado** y **Validar Entrada/Salida**. Cada uno abre la cámara correspondiente automáticamente.

### 5. Compilar como .exe para compartir

Instala PyInstaller (solo se necesita en tu PC, la persona que reciba el `.exe` no necesita instalar nada):
```bash
pip install pyinstaller
```

Genera el ejecutable:
```bash
pyinstaller --onefile --windowed --name SistemaAsistencia gui_app.py
```

Esto crea una carpeta `dist/` con `SistemaAsistencia.exe` adentro. Ese es el archivo que compartes.

**Muy importante — qué más debe llevar la persona junto al .exe:**
El `.exe` NO incluye el `.env` (por seguridad, nunca se empaqueta). Debes:
1. Copiar `SistemaAsistencia.exe` (de la carpeta `dist/`)
2. Crear un archivo `.env` **en la misma carpeta** donde pongas el `.exe`, con:
   ```
   BACKEND_URL=http://TU_IP_LOCAL:8000
   ```
   (la IP de tu PC en la red, la que sacaste con `ipconfig` — ver sección 3)

3. Enviarle ambos archivos juntos (el `.exe` y el `.env`) — por ejemplo comprimidos en un `.zip`

**Requisitos para que funcione:**
- Tu PC con el backend corriendo (`uvicorn main:app --host 0.0.0.0 --port 8000`)
- Ambas PCs conectadas a la misma red (mismo WiFi/router)
- El firewall de Windows permitiendo la conexión (ver sección 3)
- La otra persona necesita una webcam en su PC

**Nota:** el `.exe` es liviano porque el cliente NO usa DeepFace/TensorFlow directamente — solo abre la cámara y manda fotos por HTTP. Todo el procesamiento pesado de reconocimiento facial sigue ocurriendo en tu backend.

## Ajustar la sensibilidad del reconocimiento

En `main.py` está esta línea:
```python
UMBRAL_DISTANCIA = 10.0
```
- Si el sistema **rechaza empleados que sí son ellos** → sube el número (ej: 12)
- Si el sistema **confunde a una persona con otra** → baja el número (ej: 8)

Te recomiendo hacer varias pruebas reales con distintos empleados y ajustar este valor antes de poner el sistema en producción.

## Notas importantes

- El detector facial usado es `opencv` (rápido, sin descargas extra). Si quieres más precisión a costa de velocidad, puedes cambiar `DETECTOR_BACKEND` en `face_utils.py` a `"retinaface"` o `"mtcnn"`.
- La primera vez que corras el backend, DeepFace descargará automáticamente el modelo "Facenet" (~90MB), es normal que tarde un poco.
- El endpoint `GET /asistencia` te sirve para consultar los últimos 50 registros mientras no tengas un dashboard.