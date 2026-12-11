# Configurar el acceso de administrador

El registro público crea usuarios normales; no crea filas en `administradores`. Para dar
acceso a un usuario existente, ejecuta una sola vez el comando desde la raíz del proyecto y
con la conexión del entorno correcto, si tienes acceso a una consola:

```powershell
python -m Backend.provision_admin
```

El proceso pide el documento de un usuario ya registrado, solicita dos veces un código nuevo
sin mostrarlo y exige escribir `CREAR_ADMINISTRADOR` para confirmar.

El comando crea o actualiza el registro de `administradores`, asigna el rol
`administrador` al usuario y rechaza códigos ya asignados a otra cuenta. No guarda datos si se
cancela o falla la validación. No incluyas documentos ni códigos en argumentos de terminal,
variables del repositorio, capturas, logs o commits. No lo ejecutes contra producción hasta
confirmar que la consola apunta a la base correcta.

Los códigos nuevos se almacenan como hashes Argon2. Los códigos de texto plano existentes
siguen siendo válidos y se convierten a hash al iniciar sesión correctamente. Antes de desplegar
esta versión, aplica la migración que amplía la columna:

```powershell
python -m alembic -c Backend/alembic.ini upgrade head
```

No reduzcas manualmente la columna ni insertes hashes truncados.

## Render sin acceso a Shell

El bootstrap por variables solo se activa cuando están configuradas **ambas** variables en el
servicio Docker del backend:

- `ADMIN_BOOTSTRAP_DOCUMENTO`: documento de un usuario ya registrado.
- `ADMIN_BOOTSTRAP_CODE`: código nuevo (de 1 a 30 caracteres).

Configúralas en el panel privado de Render y despliega la versión que incluye este bootstrap.
Al iniciar, la API verifica el usuario y el correo, crea o actualiza su registro administrativo
y asigna el rol `administrador`. Si la cuenta no existe, no tiene correo, o el código pertenece
a otro administrador, el arranque falla con un mensaje sin incluir los valores configurados.
Sin ninguna de las dos variables, el arranque normal no cambia.

Después de confirmar que el despliegue inició correctamente, **elimina ambas variables y guarda
los cambios** para provocar otro despliegue. No las dejes configuradas: mientras estén presentes,
cada reinicio vuelve a aplicar el código. Nunca envíes sus valores por chat ni los agregues al
repositorio.

Después de completarlo, inicia sesión con el documento existente y el código nuevo que
ingresaste. Si el usuario aún no está registrado o no tiene correo, corrige eso primero y vuelve
a ejecutar el comando.
