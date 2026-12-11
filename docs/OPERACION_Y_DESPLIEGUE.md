# Operación y despliegue

## Alcance del entorno

La configuración actual es de desarrollo local: React sirve la interfaz, FastAPI expone la
API y MySQL mantiene los datos. Compose publica los servicios solo en `127.0.0.1`; el backend
usa `--reload` y el frontend el servidor de desarrollo. No usar esta topología como producción
ni exponer sus puertos directamente a Internet.

## Preparación local

Requisitos: Docker Desktop/Compose, Python 3.12 y Node.js 22 para ejecutar los componentes
fuera de contenedores. En la raíz del repositorio:

```powershell
Copy-Item .env.example .env
```

Reemplace los valores marcador por credenciales aleatorias de desarrollo. Configure una clave
`JWT_SECRET_KEY` de al menos 32 caracteres. No copie secretos a tickets, capturas, terminales
compartidos ni commits. Las variables de correo, IA y registro de asesor son opcionales para
los servicios que las usan. El archivo `.env` está excluido de Git.

Valide la configuración sin imprimir sus valores y arranque:

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose ps
```

La interfaz local queda en `http://127.0.0.1:3000`; la API en
`http://127.0.0.1:8000`. Los endpoints `/health/live` y `/health/ready` permiten comprobar,
respectivamente, el proceso y la conexión a la base. El puerto host de MySQL es 3307 por
defecto. La URL para el navegador se configura mediante `REACT_APP_API_URL`.

<<<<<<< HEAD
## Producción con Aiven y Render

La configuración local de Compose no es una configuración de producción. En Aiven, crea la
base `billetera` y un usuario de aplicación con permisos solo sobre esa base. Copia el hostname,
puerto, usuario y contraseña desde la página de conexión del servicio; no uses el hostname
interno `mysql` de Compose ni publiques credenciales en el repositorio.

Descarga el certificado CA de Aiven y cárgalo en Render como un **Secret File**, por ejemplo
`/etc/secrets/aiven-ca.pem`. Configura estas variables en el servicio de Render:

| Variable | Valor |
| --- | --- |
| `DB_HOST` | Hostname del servicio MySQL de Aiven |
| `DB_PORT` | Puerto de MySQL mostrado por Aiven |
| `DB_USER` | Usuario de aplicación de Aiven |
| `DB_PASSWORD` | Contraseña guardada como secreto en Render |
| `DB_NAME` | `billetera` |
| `DB_SSL_CA` | `/etc/secrets/aiven-ca.pem` |
| `JWT_SECRET_KEY` | Secreto aleatorio de al menos 32 caracteres |
| `CORS_ALLOWED_ORIGINS` | Origen HTTPS real del frontend, sin `*` |

Con `DB_SSL_CA`, PyMySQL valida la cadena del certificado y el hostname TLS. El backend rechaza
una conexión cuyo hostname termina en `.aivencloud.com` si no se configura esa CA. No guardes el
contenido del certificado ni la contraseña en Git, `DATABASE_URL` en texto plano, logs o tickets.
Restringe en Aiven las conexiones entrantes a las IP de salida que Render muestre para el servicio;
no habilites acceso desde cualquier dirección.

Configura el health check de Render en `/health/ready` para que valide la conexión MySQL además
de la disponibilidad del proceso.

La imagen del backend aplica `alembic upgrade head` antes de iniciar Uvicorn. El workflow de
release existente despliega la imagen de GHCR a Render mediante `RENDER_DEPLOY_HOOK_URL` y
verifica `PRODUCCION_URL`; ambas deben configurarse en el entorno protegido `produccion` de
GitHub. Antes de importar una copia en Aiven, mantén la API sin desplegar o sin escrituras,
verifica que la base destino esté vacía, restaura la copia y después ejecuta `alembic upgrade
head`. No ejecutes `stamp head` ni restaures sobre una base con datos no respaldados.

## Frontend Static Site en Render

El Blueprint de la raíz, `render.yaml`, define el Static Site a partir del repositorio
`mateus2041/financiero`, rama `main`, con `Frontend` como Root Directory. Usa `npm ci && npm run
build`, publica `Frontend/build` y reescribe las rutas de navegación a `/index.html` para que
las rutas de React Router también funcionen al abrirlas o actualizarlas directamente.

Render debe recibir `REACT_APP_API_URL` como variable del entorno de build con la URL HTTPS
pública de la API, sin credenciales ni secretos. Es una variable `REACT_APP_` y queda visible en
el código descargado por el navegador; úsala solo para la dirección pública del backend. El
repositorio y el `.env` local no contienen actualmente una URL pública del backend, por lo que
hay que obtenerla del servicio de API antes del despliegue funcional.

Después de crear el Static Site, configura en el servicio del backend
`CORS_ALLOWED_ORIGINS` con el origen HTTPS exacto asignado por Render al frontend, sin ruta y
sin comodines. Guarda los cambios y reinicia/repliega la API. El backend debe tener una URL
HTTPS accesible desde el navegador; la configuración local `127.0.0.1:8000` no sirve en
producción.
=======
## Despliegue en Render

El servicio Docker del backend debe usar el repositorio `mateus2041/financiero`, con
**Root Directory** vacío (raíz del repositorio), **Dockerfile Path**
`Backend/Dockerfile` y **Docker Build Context** `.`. El contexto es la raíz porque el Dockerfile
copia `Backend/requirements.lock` y `Backend/`; no configures `Backend` como contexto. Deja
**Start Command** vacío para que Render ejecute el `CMD` de la imagen. Uvicorn escucha en
`0.0.0.0` y usa `PORT` de Render, con `8000` como valor local predeterminado.

Configura en el servicio las variables `APP_ENV=production`, `DB_HOST`, `DB_PORT`, `DB_USER`,
`DB_PASSWORD`, `DB_NAME` y `JWT_SECRET_KEY` con los datos del proveedor MySQL. Usa el host y
puerto de conexión accesibles desde Render, no el hostname local `db`; `JWT_SECRET_KEY` debe
tener al menos 32 bytes. `CORS_ALLOWED_ORIGINS` (o `CORS_ORIGINS`) debe contener el origen
concreto del sitio estático, sin comodines.

Configura `EMAIL_USER`, `EMAIL_PASS`, `MAIL_SERVER` y `MAIL_PORT` si se habilita el correo.
`LLM_BASE_URL`, `LLM_API_KEY` y `LLM_MODEL` configuran el proveedor de IA; el código incluye
valores predeterminados para URL y modelo, mientras que la clave solo se necesita para usar
ese proveedor. `ASESOR_REGISTRATION_CODE` es opcional. Añade secretos solo en el panel de
Render; no subas `.env`. El `.dockerignore` excluye archivos `.env` del contexto de construcción.

El frontend React se despliega como un **Static Site** independiente: mismo repositorio,
**Root Directory** `Frontend`, comando de build `npm ci && npm run build`, directorio publicado
`build`, y `REACT_APP_API_URL` apuntando a la URL pública del backend. Añade el origen público
del frontend a `CORS_ALLOWED_ORIGINS` en el backend. No uses el Dockerfile de backend para el
sitio estático.
>>>>>>> 3c1a2cac70f5167762d39335707f73723a3841a3

## Esquema y migraciones

Después de que MySQL esté saludable, Compose ejecuta `alembic upgrade head` antes de iniciar la
API. Si la base está vacía, Alembic crea el esquema; en bases existentes aplica las migraciones
pendientes. El backend no debe crear ni alterar tablas fuera de este paso.

Una base preexistente sin historial Alembic puede detener el servicio de migración. No fuerce
`stamp head` ni borre el volumen: primero respalde la base, compare el esquema y siga el
procedimiento de adopción revisado en [migraciones](../Backend/docs/migraciones.md). No ejecute
`downgrade` contra datos que necesite conservar.

## Respaldo cifrado y restauración de ensayo

Se requiere Docker Compose, `age` y un destinatario público de age. Proteja la clave privada
fuera del repositorio y fuera del servidor que recibe el respaldo; no guarde la clave privada
junto a los archivos cifrados.

```bash
BACKUP_AGE_RECIPIENT='age1...' ./scripts/backup-mysql.sh
```

El script genera un volcado consistente, lo comprime y cifra antes de escribir en `backups/`,
directorio excluido de Git. No hay programación, destino remoto ni política de retención
configurados. El equipo debe definirlos y custodiarlos antes de operar con datos reales.

Para un ensayo, el descifrado usa la identidad age disponible para el usuario que ejecuta
`age`. La restauración exige un nombre nuevo y rechaza bases que ya existan:

```bash
RESTORE_DATABASE=billetera_restore ./scripts/restore-mysql.sh backups/archivo.sql.gz.age
```

Compruebe manualmente las tablas y conteos de la base restaurada, registre el resultado y
elimínela solo mediante el proceso aprobado para datos de prueba. El script no elimina bases
ni modifica una existente; si falla a mitad de camino, la base nueva puede quedar incompleta
y debe investigarse antes de repetir.

## Verificación de requisitos

En un servidor Linux, ejecute `bash scripts/verificar-requisitos.sh`. Los umbrales por defecto
son valores iniciales para esta topología (2 CPU, 4 GiB RAM, 20 GiB libres, Docker 24 y puertos
3307/8000/3000); no son mediciones de carga ni especificación de producción. Ajuste `MIN_CPU`,
`MIN_RAM_MB`, `MIN_DISK_GB` y `PORTS` a una ficha basada en mediciones del ambiente objetivo.
Código de salida 0 significa que pasan los chequeos; 1, que hay requisitos que no cumplen; 2,
que falta un medio para inspeccionar o hay un parámetro inválido. El script no inventa la
salida real del servidor.

## CI, mantenimiento y controles pendientes

`.github/workflows/ci.yml` ejecuta pruebas backend, pruebas frontend y build de producción en
GitHub Actions y aplica un umbral mínimo de cobertura backend. `.github/workflows/release.yml`
construye y publica la imagen financiera en GHCR; el despliegue público requiere configurar
`RENDER_DEPLOY_HOOK_URL` y `PRODUCCION_URL` en el entorno protegido de GitHub.
Los cambios de dependencias deben pasar por revisión de los manifiestos y lockfiles existentes.

Antes de un despliegue real se requiere, como mínimo: proveedor/servidor y dominio aprobados;
TLS y reverse proxy; secretos del ambiente; CORS con orígenes reales; MySQL aislado de Internet;
migración ensayada; backup cifrado con retención y restauración medida; monitoreo/alertas;
pruebas de autorización y aceptación; y plan de rollback. Ningún costo, RPO/RTO, nivel de
disponibilidad o resultado de aceptación se considera medido o acordado en este repositorio.
