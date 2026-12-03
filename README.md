# Bongo Cat Auto Reclamo Visual

Abre el cofre normal de Bongo Cat para Steam en Windows cuando su boton gratuito aparece listo. Usa reconocimiento visual y un clic normal. No modifica archivos del juego, el contador ni el temporizador. No abre cofres de pago ni genera pulsaciones para conseguir recompensas. Es una herramienta no oficial.

## Uso en Windows 10 y 11

1. Instala Python 3.10 o posterior si no lo tienes. Descomprime el ZIP.
2. Abre Bongo Cat desde Steam. Ejecuta `Probar-deteccion.cmd` para comprobar el reconocimiento sin pulsar nada.
3. Cuando veas el **boton gratis de un cofre normal ya listo**, pon el puntero sobre el centro y pulsa **Ctrl+Alt+F8**. Sin hacer clic ni mover la ventana, aparta el puntero del boton en menos de tres segundos. La consola confirmara la calibracion.
4. Si la consola indica que lo detecta, cierra la simulacion con **Ctrl+Alt+F9** y ejecuta `Iniciar.cmd`. Se reutiliza la calibracion. Puedes cerrarlo en cualquier momento con **Ctrl+Alt+F9**.
5. Deja visible Bongo Cat. El programa solo actua despues de unos segundos sin actividad y tras confirmar que el boton sigue visible. Si cambia el tamano de la ventana, la escala de Windows, la apariencia o la posicion del boton dentro de la ventana, vuelve a calibrar.

No calibres sobre otro control, como una compra o un intercambio. No funciona en una pantalla bloqueada, con la ventana tapada, ni como servicio en segundo plano. No requiere permisos de administrador. No descarga archivos ni envia datos. La calibracion local se guarda en `%LOCALAPPDATA%\BongoAutoVisual\calibration.json`. Para desinstalarlo, cierra la consola y borra la carpeta descomprimida; la calibracion es opcional.

## Pruebas

- `python bongo_auto_visual.py --self-test`: deteccion visual sintetica, espera de inactividad, ventana oculta y bloqueo de clics repetidos.
- `python bongo_auto_visual.py --probe`: detecta la ventana sin hacer clic.
- `python bongo_auto_visual.py --simulate`: prueba visual en tu pantalla sin abrir el cofre.
