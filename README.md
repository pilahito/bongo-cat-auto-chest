# Bongo Cat Auto Reclamo Visual

Abre hasta dos cofres normales de Bongo Cat para Steam en Windows, cuando cada boton calibrado aparece listo. Cada reclamo puede gastar los 1.000 clics de juego que exige el propio boton; esta herramienta no genera esos clics ni realiza compras. Usa reconocimiento visual y un clic normal, sin modificar archivos, contadores ni el temporizador del juego. No es una herramienta oficial.

## Uso en Windows 10 y 11

1. Instala Python 3.10 o posterior si no lo tienes y descomprime el ZIP.
2. Abre Bongo Cat desde Steam y ejecuta **Probar-deteccion.cmd** para comprobar el reconocimiento sin pulsar nada.
3. Cuando veas el **boton de reclamo de un cofre normal listo**, apunta a su centro. Para el primer cofre pulsa **Ctrl+Alt+F8**; para el segundo pulsa **Ctrl+Alt+F7** sobre su propio boton. Aparta el puntero en menos de tres segundos sin hacer clic ni mover la ventana. Hazlo por separado para cada boton. La consola indica que cofre se ha guardado y detectado.
4. Si ambos se detectan bien, cierra la simulacion con **Ctrl+Alt+F9** y ejecuta **Iniciar.cmd**. Los cofres calibrados quedan activos; uno sin calibrar no se toca. Una calibracion de la version anterior se conserva como cofre 1. **Ctrl+Alt+F9** detiene el programa.
5. Deja visible Bongo Cat. El programa solo actua despues de unos segundos sin actividad y tras confirmar que el boton sigue visible. Si cambia el tamano, la escala, la apariencia o la posicion de los botones, recalibra.

No calibres sobre otro control, como compras o intercambios. Si el juego usa un unico boton en la misma posicion para ambos cofres, configura solo ese boton: dos puntos superpuestos no se aceptan. El juego sigue aplicando sus propios requisitos de progreso y espera. El programa no funciona con la pantalla bloqueada, con el boton tapado o con varias ventanas compatibles abiertas. No requiere permisos de administrador, no descarga archivos ni envia datos. La calibracion se guarda en %LOCALAPPDATA%\BongoAutoVisual\calibration.json.

## Pruebas

- python bongo_auto_visual.py --self-test: pruebas sinteticas de calibracion, migracion, deteccion, dos cofres, ventana ambigua e inhibicion de repetidos.
- python bongo_auto_visual.py --probe: detecta la ventana sin hacer clic.
- python bongo_auto_visual.py --simulate: detecta cofres sin hacer clic.
