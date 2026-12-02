# Actualización de interfaz — UI 1.21 (propuesta)

Esta rama rediseña exclusivamente el **instalador de escritorio Windows** de Bongo Cat Auto Chest. No altera el motor de parches, las fichas, las estadísticas ni la lógica de los cofres.

## Cambios
- Panel de control oscuro dividido en cuatro pasos: localizar juego, compatibilidad, instalación/restauración e inicio automático.
- Indicador visible de estado: **Sin comprobar / No compatible / Listo para instalar / Mod instalado / Error**.
- Botón principal de instalación destacado y botón para restaurar el original siempre identificado.
- Integración de los controles de Steam y reparación de Windows en una sección independiente.
- Ruta del juego con nombre accesible, selección de carpeta validada y revisión al cambiar de ruta.
- Enlace al repositorio público, recordatorio de atajos y aviso sobre copias de seguridad.

## Verificación pendiente
El proyecto usa WinForms y el compilador de .NET Framework en Windows. Esta actualización fue aplicada a través del repositorio pero **no se ha compilado ni probado sobre Windows en esta sesión**.

Al revisar:
1. Ejecuta `powershell -ExecutionPolicy Bypass -File .\build.ps1 -Test`.
2. Abre `artifacts\BongoCatAutoChest.exe` y verifica la visualización al 100 % y 150 % de escalado DPI.
3. Comprueba estados de carpeta vacía, ruta no compatible, mod instalado y errores.
4. Prueba los botones de Steam, reparación al iniciar Windows y restauración en una instalación de prueba con el juego cerrado.

No distribuir como release estable hasta pasar estos controles.