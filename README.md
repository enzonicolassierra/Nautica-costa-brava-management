# COSTA BRAVA MANAGEMENT — Edición de presentación 1.0

Aplicación de gestión náutica basada en el proyecto original recibido. Incluye panel web responsive con imagen de marina integrada localmente, acceso con usuario y contraseña, datos ficticios de muestra, módulos de clientes, embarcaciones, cargos, mensualidades, pagos, cuenta corriente y exportaciones CSV.

## Qué se entrega

- **Identidad visual de presentación**: portada con fotografía de marina generada para esta demo, almacenada dentro del proyecto para que se vea también sin depender de imágenes externas.

- **Demo web lista para publicar**: Dockerfile y `render.yaml` para desplegar en Render con almacenamiento persistente.
- **Aplicación de escritorio Windows**: lanzador basado en pywebview y scripts para compilar un ejecutable e instalador `.exe` con PyInstaller + Inno Setup.
- **Datos de demostración**: se crean automáticamente en una base nueva. Son ficticios y permiten mostrar el sistema desde el primer acceso.
- **Acceso protegido**: sesión con cookie firmada; las rutas de API requieren autenticación.
- **Exportación** de clientes y movimientos a CSV y endpoint de respaldo de base de datos.

## Credenciales de muestra

- Usuario: `demo`
- Contraseña: `CostaBrava2026!`

En el despliegue online, estas credenciales son deliberadamente de demostración. Cambiá `DEMO_PASSWORD` desde las variables de entorno antes de usar el sistema con información no pública. No cargues información real de clientes en una demo compartida.

## Publicar la demo online (para compartir un enlace)

Este ZIP no puede publicar por sí solo una web ni crear un dominio: hace falta una cuenta de hosting y autorizar el despliegue. El proyecto queda preparado para Render:

1. Descomprimí la carpeta `costa_brava_management`.
2. Subí esa carpeta a un repositorio GitHub propio.
3. En Render, elegí **New + → Blueprint** y conectá ese repositorio.
4. Render leerá `render.yaml`, construirá el contenedor y configurará el disco persistente.
5. Esperá el estado **Live**. Render te asignará una URL `https://...onrender.com` que podrás enviar a la empresa.
6. Entrá con las credenciales de muestra indicadas arriba.

El Blueprint usa un servicio Starter con disco persistente porque SQLite necesita almacenamiento persistente. El costo y disponibilidad del hosting dependen del plan vigente de Render. No publiques el servicio en un plan sin disco persistente si querés conservar los registros entre reinicios.

### Variables de entorno

- `SESSION_SECRET`: clave aleatoria para firmar sesiones (Render la genera automáticamente desde el Blueprint).
- `DEMO_USER`: usuario de muestra (por defecto `demo`).
- `DEMO_PASSWORD`: contraseña de muestra (cambiar antes de una presentación pública).
- `COSTA_BRAVA_DATA`: carpeta de datos persistentes (`/var/data` en Render).
- `COOKIE_SECURE=1`: exige cookies HTTPS en hosting.

## Ejecutar en Windows sin compilar instalador

Requiere Python 3.11 o superior. Doble clic en `INICIAR.bat`; instala dependencias y abre la versión web local en el navegador. Los datos se guardan en el perfil del usuario, dentro de `.costa_brava_management`.

## Generar el instalador de Windows (.exe)

La compilación del `.exe` debe hacerse en Windows (este paquete fuente no contiene un binario Windows precompilado):

1. Instalar Python 3.11+ y marcar **Add Python to PATH**.
2. Instalar **Inno Setup 6** desde https://jrsoftware.org/isinfo.php.
3. Doble clic en `build_windows.bat`.
4. Al terminar, el instalador queda en `dist\installer\CostaBravaManagement_Setup.exe`.
5. Ese instalador instala la app y crea accesos directos. La base local queda en `%APPDATA%\CostaBravaManagement`.

## Funcionalidades actuales

- Dashboard con indicadores globales y últimos cargos.
- Alta y consulta de clientes.
- Alta y consulta de embarcaciones vinculadas a clientes.
- Registro de cargos por guardería y servicios adicionales.
- Generación de mensualidades evitando duplicar el cargo del mismo período por embarcación.
- Registro de pagos y medios de pago.
- Cuenta corriente por cliente mediante API (`/api/account/{client_id}`).
- Exportación CSV de clientes y movimientos.
- Datos de prueba generados automáticamente cuando la base está vacía.

## Alcance y advertencias profesionales

Esta es una **edición de demostración/portfolio**, no un ERP certificado ni un sistema contable o de facturación fiscal. La demo online usa una cuenta compartida y los datos de ejemplo pueden ser modificados por quien tenga acceso. Para operar comercialmente con múltiples empleados o clientes reales hacen falta usuarios individuales, permisos por rol, recuperación de contraseña, auditoría, protección reforzada contra abuso, políticas de privacidad, pruebas de carga y migración a PostgreSQL/servicio gestionado. No se debe utilizar para emitir comprobantes fiscales ni almacenar datos sensibles en esta edición.
