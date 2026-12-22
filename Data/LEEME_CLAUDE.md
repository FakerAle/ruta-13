# Ruta 13 · El último viaje

## Encargo para Claude Code

Trabaja sobre una rama o copia del proyecto de Unity para móvil. Conserva los archivos originales. Si solo tienes este paquete, identifica primero la ubicación del proyecto o inicializa uno en una carpeta nueva con el editor instalado. Mantén el trabajo separado de otros juegos y canales.

Tu objetivo es implementar el recorrido completo del PDF, desde el acceso hasta la llegada del nivel 130 y las diez rutas adicionales. La maqueta HTML sirve para entender el tablero. El resultado de producción se construye en Unity y Blender.

1. Lee el documento maestro. Consulta la página 4 para el primer movimiento, la 7 para el nivel 126 y las páginas 14 a 17 para el audio. Las páginas 23 a 42 contienen el atlas.
2. Abre Probar_Ruta_13.html en un navegador local y pulsa «Activar sonido». Recorre N001, N053, N126 y N130. Los controles de la maqueta son gratuitos. No hay guardado, login, compras ni publicidad en ella. El audio de esta prueba es una mezcla básica de tres pistas con efectos. El MP3 ilustra la dirección musical completa.
3. Registra qué editor, paquetes y dispositivo tienes. Ejecuta los verificadores y guarda el resultado. Mantén los datos de referencia para comparar cada cambio. No sobrescribas compras, proyectos ni perfiles existentes.
4. Construye un núcleo C# que calcule la conexión y la victoria sin depender del render. Valida cada giro y la ruta completa antes de animar. La conexión al consumir el último giro gana. Los cruces mantienen la dirección. Verifica en N053 que el bus atraviese la celda 23 y en N126 la 36.
5. Implementa N001 y N126 con tablero, efectos, guardado, primera recompensa y reintento. Continúa con campaña, extras, radio, garaje, tienda y pruebas de dispositivo. Mantén un registro de decisiones, un listado de fallos reproducibles y el estado de los 140 niveles.
6. Prepara las compras y los anuncios en entornos de prueba. Mantén desactivados la publicación y los cobros reales. Identifica como pendiente todo lo que requiera credenciales o validación externa. Registra los cambios de diseño y compara antes y después.
7. Entrega las fuentes de Unity y Blender, una compilación para probar, el informe por dispositivo, el registro de fallos y un video corto del recorrido real. No marques como verificado aquello que solo se haya simulado.

## Cómo comprobar los datos

Ejecutar desde la carpeta que contiene este archivo, con Python 3.9 o superior y una versión reciente de Node.js. Las pruebas no necesitan instalar paquetes.

```sh
python3 pruebas/verificar.py
python3 pruebas/verificar_premios.py
python3 pruebas/verificar_audio.py
node pruebas/verificar_html.cjs
```

- verificar.py enumera las rutas simples posibles por conectores, compara el mínimo y reproduce la solución. Comprueba el saldo de los doce perfiles. El archivo pruebas/resultado.txt contiene la ejecución de referencia.
- verificar_premios.py modela premios repetidos, eventos tardíos y compras simuladas. Sustituirlo en producción por pruebas del código y de las tiendas reales en sus entornos de ensayo.
- verificar_audio.py comprueba los doce WAV mono a 48 kHz. No mide la percepción del usuario.
- verificar_html.cjs ejecuta el código de la maqueta con botones simulados en Node. Se deben revisar por separado el diseño visual en navegador, el altavoz, el tacto, la latencia y la adaptación de pantalla.

## Datos y reglas

- datos/niveles.json incluye los 130 niveles y X01–X10. Las casillas se numeran desde cero, por filas. Las máscaras están en la página 19. El recorrido óptimo es una referencia para pruebas. Se acepta cualquier ruta legal con las paradas en orden.
- datos/economia.json contiene el saldo inicial, el kit y los precios propuestos en Colombia. El kit y los costes siguen el orden pista, deshacer y tres giros. Los pares de los paquetes son cantidad de monedas y precio en COP. Los modelos son cosméticos. En tienda, usar la ficha localizada.
- datos/perfiles.json guarda filas con ID, descripción, pistas solicitadas, deshacer solicitados, extensiones solicitadas, videos, gasto de monedas, rechazos, saldo, mínimo antes de recibir el premio y ayudas concedidas por tipo.
- datos/saldos.csv tiene 1.560 filas de datos. Las columnas de ayudas cuentan las unidades concedidas, incluidas las del kit. Cada extensión entrega tres giros. Las solicitudes se distribuyen proporcionalmente durante los 127 niveles a partir de N004. Los videos se reparten entre los 130 niveles. La única compra de monedas en estas pruebas es de 900 en N008 del perfil 11.
- El perfil 04 llega a 9.820 antes de comprar cosméticos. Es un patrón de gasto modelado. No es un saldo universal. Las simulaciones suponen que se termina cada nivel y que, si faltan monedas para una ayuda, se puede jugar de nuevo sin coste.
- En caso de discrepancia, las imágenes definen el aspecto. Los JSON definen conexiones y configuración. Las decisiones de diseño y validación se documentan en el PDF. Resolver cualquier cambio con una nueva versión de los datos y sus pruebas.

## Música y sonido

Escucha Ruta_13_Muestra.mp3. La intención es sentir el regreso a casa a través de la radio. El motivo re, si, la, sol dura un compás a 96 BPM. El cierre reutiliza el motivo en versión corta. La música y los efectos se sintetizaron para la maqueta. No se incluyen voces grabadas ni muestras de terceros.

- En audio/ están las cuatro capas musicales sincronizadas de 40 segundos. Mantener los puntos de inicio alineados y las colas al pasar por cero. Atenuar las capas en lugar de reiniciar el tema en cada giro.
- Separar música, efectos, radio y ambiente. Distribuir lluvia y motor en ambiente. Probar cada acción con el sonido desactivado. Ninguna información crítica puede depender exclusivamente del audio.
- La radio debe sonar cercana, con una interpretación natural y subtítulos. Dejar espacio para el diálogo. Preparar una toma de prueba autorizada antes de producir todas las líneas.
- El MP3 tiene fines de escucha. Importar los WAV en Unity. Evitar reproducir la mezcla de muestra sobre las capas.
- Si deseas regenerar los datos o sonidos, hazlo en otra copia. fuentes/generar.py reescribe datos y fuentes/componer.py reescribe los WAV con Python, NumPy y SciPy. El generador de sonido también crea escucha.wav como mezcla de referencia. La maqueta HTML incluye una copia local de los datos y de su propio audio. Si cambias los tableros, actualiza también esa copia y repite las pruebas.
