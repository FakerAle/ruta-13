# Registro de pruebas

## Versión 0.3.1 · 20 dic 2026 (cuenta y ranking reales)

Contra los servicios de verdad de Unity (proyecto Ruta13, entorno production), desde el editor:

| Prueba | Resultado |
|---|---|
| Compila con los paquetes nuevos (Authentication 3.9.0, Cloud Save 3.4.2, Leaderboards 2.4.0, Deployment 1.8.0) | Sin errores |
| `probar_nucleo.sh` | 106 de 106 (antes salía mal la del texto con espacios dobles: fallo 53) |
| Tres tablas desplegadas | Las tres «Deployed» |
| ClaudeX enviado con el código del juego (`RankingUnity.Enviar`) y leído con `Pedir` | Puesto 1 en las tres, niveles, fecha y bus bien; el puesto que da Unity empieza en 0 y el juego suma 1 |
| Jugador de prueba empata con ClaudeX y llegó después | Queda segundo |
| Manda menos niveles con otro nombre y bus | No baja; cambian nombre y bus |
| Manda más niveles | Pasa arriba |
| Copia en la nube: subir sobre vacía, subir creyendo vacía, subir sobre la vista, subir sobre una vieja, otro escribe por detrás | Subida, Cambio, Subida, Cambio, Cambio: nunca pisa lo de otro teléfono |
| Borrar la cuenta | Borra copia y jugador. Su fila seguía en la tabla (fallo 54); ya queda sin nombre, con 0 y no se enseña. Las dos filas de prueba se quitaron después con el cliente de administración del editor |
| El juego entero como ClaudeX con los servicios reales | Sube su partida sola (13.140 letras, con N130 y F050), envía sus filas, el ranking enseña las tres tablas sin el aviso de prueba, Ajustes dice «Conectado» y «Cerrar sesión». Consola limpia |

**No probado por mí, a propósito**: entrar con una cuenta real de Google, Apple o correo (hace falta la clave de alguien). La página de Unity se abre desde el juego; lo que pasa después lo prueba el dueño.

Quitar una fila de prueba (solo con el editor abierto y con permiso): `Data/nube/quita_fila.cs.txt`, que llama a `DeleteLeaderboardPlayerScoreAsync` del cliente de administración que usa la ventana de despliegue.

## Versión 0.3.0 · 20 dic 2026

«Simulado» = teléfono simulado en el Mac; ninguna prueba es de un teléfono físico. Los fallos que salieron están en `Fallos.md` (del 48 en adelante).

| Nivel o pantalla | Equipo | Qué se hizo | Se esperaba | Se obtuvo |
|---|---|---|---|---|
| Los 1.260 tableros, partidas viejas y sonido | Programa aparte (`probar_nucleo.sh`) | Soluciones únicas, dificultad, abrir partidas de la 0.1 y la 0.2, volumen de cada sonido | Todo en regla | 106 pruebas de 106 |
| Partida de ClaudeX: N001–N130, X01–X09, T001–T050 y F001–F050 | Unity en el Mac, a 6× | Robot que toca donde tocaría un dedo, jugada por jugada, sin saltarse nada (50 min) | Ganar cada nivel con el mínimo, cobrar y pasar al siguiente | 239 de 239, 0 errores. Ganó el robot Tuerca en el salto 50. Esa es la marca que enseña el ranking (`Data/claudex`) |
| T051–T150 y F051–F100 | Unity en el Mac, a 8× | Robot rápido, con viaje, llegada y finales completos | Ganar y pasar al siguiente | 150 de 150, 0 errores |
| Siete vehículos nuevos | Unity en el Mac | Comprarlos con monedas, verlos en garaje, inicio y tablero | Precio exacto, se descuenta una vez, faros y humo en su sitio | Bien: los seis por monedas suman 47.500 y se descontaron exactos. Tuerca no se vende |
| Ranking | Unity en el Mac | Entrar sin cuenta, ponerse nombre, cambiarlo gratis, cambiarlo otra vez | Pide cuenta, luego nombre; el segundo cambio pregunta y cobra 1.000 | Bien: de 17.000 a 16.000 monedas. **La cuenta y el ranking son de prueba: no salen del teléfono** |
| «Hasta el mar» gratis | Unity en el Mac, con la partida de ClaudeX (130 ganados) | Inicio > «Gratis · Seguir» > subir la talanquera | Se abre sin cobrar | Bien: 170 niveles abiertos, saldo igual, ninguna compra registrada |
| Peajes 301 y 701, morral, Dúo de carretera | Unity en el Mac | Mirar la tienda | Siguen a 4.900 y 19.900 pesos | Bien. **Nada se cobró: la tienda es de mentira** |
| Ruta 3013: portada, mapa, diez capítulos, huecos negros, registros, final | Unity en el Mac | Verlos y jugar el salto 5 entero | El bus entra por un hueco y sale por el del mismo color | Bien después de corregir el fallo 51 |
| Finales nuevos (T150 y F100) | Unity en el Mac | Verlos enteros | Radio, postal y botón | Bien |
| Maltrato en N008 y en F006 | Unity en el Mac | Toques dobles, dos dedos, salir y volver a mitad de giro, app al fondo, saltar dos veces | 21 y 22 comprobaciones | Todas bien (una del robot estaba mal escrita: esperaba el premio de la historia en 3013) |
| Inglés y portugués | Unity en el Mac | Portada de 3013, garaje, ranking, inicio, radio, nivel, tienda | El texto cabe | Bien |
| Pantalla 9:16 | Unity en el Mac | Las mismas pantallas | Nada tapado | Bien |
| Android con la app 0.3.0 (versionCode 4) | Android 16 emulado, 1080×2400 | Con toques: inicio, Ruta 3013, «Gratis · Empezar historia», llamada, dos explicaciones nuevas y el salto 1 entero | Ganar, cobrar 160 y recibir el registro | Bien: Ruta perfecta, 0 errores del juego en el registro, 372 MB de memoria |
| Partida del dueño (nivel 31, 4.400 monedas, Brisa, «Faker») | iPhone 18 Pro simulado | Copia nueva, instalar la 0.3.0 encima y abrir | La conserva | Bien; ya enseña Ruta 3013 con su cinta «Gratis». **Nada de lo nuevo se jugó ahí, para no tocar su partida** |

## Versión 1.1.0 · 22 dic 2026

- **Energía con monedas** (22 dic): comprada tocando en el editor: 1.440 monedas y 30 → 240 y 90 en cuatro compras; el toque doble cobra una; con 240 avisa y no quita nada. Vista en 16:9, 19,5:9 y tableta, en los tres idiomas.
- **Pruebas automáticas**: 120 de 120 (`Data/pruebas/probar_nucleo.sh`): energía, paquetes, giros exactos con y sin paquete, regalo una sola vez, restaurar sin repetir monedas.
- **Robot tocando la pantalla**: N131 a N500, T051 a T075 y F051 a F062: 407 niveles, todos ganados dentro de los giros, 0 errores. Las últimas 12, ya con el arte nuevo.
- **iPhone 17 simulado, con toques**: hoja de Apple (abre y se cierra bien), energía 30 → 25 → 30 al ganar, retomar gratis, repetir gratis con el paquete, precios nuevos traídos de la App Store.
- **Tamaños en el editor**: 19,5:9, 16:9 y tableta.
- **Cuentas** (22 dic, lo mismo que se probó en Pixel Blox): 12 pruebas nuevas, una con dos teléfonos y cuatro correos haciendo 7.200 pasos al azar: ninguna partida quedó en dos cuentas. En el editor, tocando: entrar a mitad de un nivel, doble toque, cerrar sin conexión y con ella, otro correo, cuenta con viaje (cancelar y aceptar), sesión vencida y dos teléfonos. Contra los servidores de verdad: 31 de 31, con jugadores de prueba ya borrados.
- **Actualización obligatoria**: los mismos casos de Pixel Blox en las pruebas automáticas; en el editor no corta el nivel, no se cierra y se quita sola si baja el mínimo.
- **Sin probar todavía**: Google, anuncios, compras con cuenta de pruebas y teléfonos de verdad.

## Versión 0.2.1 · 20 dic 2026

| Nivel o pantalla | Equipo | Qué se hizo | Se esperaba | Se obtuvo |
|---|---|---|---|---|
| Cuenta de fichas mal acomodadas, los 1.110 tableros | Programa aparte (`probar_nucleo.sh`) | Contar en cada jugada hasta ganar | Nunca cero antes de ganar, cero al ganar | Bien (104 pruebas de 104) |
| N029 con el círculo suelto, como en la captura del dueño | Android 16 simulado | Con toques: llegar a la casa con una ficha mal, esperar y corregirla | Aviso «Tienes una ficha mal acomodada», rojo, y al corregir se va y el bus sale | Bien, 0 errores |
| N026, N028, N061, N117, N198, N965, T001 y T006 | Unity en el Mac | Dejar cada uno llegando mal | El motivo correcto (carretera, gente u hojas, orden) y que no tape el tablero | Bien; en 9:16 se recoge a los 5 s |
| Romper el camino, Deshacer, reiniciar, quedarse sin giros, salir y volver | Unity en el Mac | Con el aviso a la vista | Se va o vuelve según toque | Bien |
| Inglés y portugués; movimiento reducido | Unity en el Mac | Mirar el aviso | El texto cabe; sin vaivén | Bien |
| Toques dobles y salidas a mitad de giro en N008 | Unity en el Mac | Maltrato | 21 comprobaciones | 21 bien |
| Partida del dueño (nivel 31, 4.400 monedas) | iPhone 18 Pro simulado | Instalar encima y abrir | La conserva | Bien. **El aviso no se jugó ahí, para no tocar su partida** |

## Versión 0.2.0 · 20 dic 2026

«Simulado» = teléfono simulado en el Mac; ninguna prueba es de un teléfono físico. Los fallos que salieron están en `Fallos.md` (del 32 en adelante).

| Nivel o pantalla | Equipo | Qué se hizo | Se esperaba | Se obtuvo |
|---|---|---|---|---|
| Los 1.110 tableros | Programa aparte (`Data/pruebas/probar_nucleo.sh` y el verificador de `Data/generador`) | Buscar todas las soluciones de cada uno | Una sola, usando todas las losas, con el mínimo exacto | 1.110 bien, 0 malos |
| Dificultad | Jugador simulado (`Data/generador/juega.cpp`) | Jugar cada nivel muchas veces pensando solo unas jugadas adelante | Fácil al empezar y que se note desde el 10 | Al primer intento gana el 98 % hasta N013, la mitad hacia N050 y uno de cada ocho entre N051 y N100. Es una estimación: falta gente de verdad |
| N001 a N065 | Unity en el Mac, a 8× | Robot que toca donde tocaría un dedo, jugada por jugada | Ganar con el mínimo | Bien, 0 errores |
| N066 a N1000 y X05 a X10 | Unity en el Mac, a 8× | Robot rápido: aplica la solución con las reglas del juego y solo la última jugada va con el dedo; viaje, llegada, premios, finales y «Siguiente» completos | Ganar, cobrar y pasar al siguiente | 1.000 de 1.000 y los diez extras, 0 errores al terminar. Los tropiezos del camino fueron del propio robot (dos) y un error al saltar muy rápido (fallo 32 en adelante), ya corregido |
| T001 a T100 | Unity en el Mac, a 8× | Lo mismo, eligiendo el lado | Ganar, recoger la hoja y pasar a la siguiente | 100 de 100; trece nombres, bus Espanto y postal entregados |
| Peajes de 131, 301 y 701 | Unity en el Mac, tienda simulada | Pagar con los mismos botones que una persona | Abre la temporada y sigue | Bien. **Nada se cobró: la tienda es de mentira** |
| Finales de las cuatro temporadas y de la curva | Unity en el Mac | Verlos enteros y omitirlos | Conversación, postal y seguir | Bien |
| Explicaciones de piezas | Unity en el Mac | Las quince, en inglés y portugués | El texto cabe | Bien |
| Inicio, curva, ranking, radio, tienda, garaje y peaje | Unity en el Mac | En portugués | El texto cabe | Bien |
| Partida de quien probó la 0.1.0 | En memoria, con una copia | Abrirla con la versión nueva | Conserva 28 niveles y 4.220 monedas | Bien; doce mensajes de radio nuevos quedan por oír |
| Jugador nuevo: acceso, radio, N001 y llegada | Android 16 simulado, 1080×2400 | Con toques, en inglés | 440 monedas e insignia | Bien |
| Partida de la 0.1.0 (copia de la del nivel 29) | Android 16 e iPhone 17e simulados | Abrirla con la 0.2.0 y mirar inicio, mapa, radio y garaje | Nivel 29, 4.220 monedas, Brisa | Bien en los dos |
| N029 y N030 | Android 16 simulado | Veintitrés y diecinueve toques rápidos (cada 0,15 s) | Que cuenten todos | La primera vez contaron 16 de 23 (fallo 44). Corregido: todos, y Ruta perfecta en los dos |
| Se abre La curva 32 al ganar N030 | Android 16 simulado | «Siguiente» | Frase de la radio, portada del modo y llamada de entrada | Bien |
| T001 | Android 16 simulado | Losa y lado con toques, también en los bordes | Ganar con dos movimientos de sobra y recibir la hoja 1 | Bien, +200 |
| Ranking | Android 16 simulado | Escribir el nombre con el teclado del teléfono | Aparece la fila propia en su puesto | Bien. **Los demás nombres son de ejemplo** |
| Radio, tienda, garaje, mapa y botón Atrás | Android 16 simulado | Recorrerlos | Sin errores en el registro | Dos fallos (45 y 46), corregidos; repetido con 0 errores |
| Memoria | Android 16 simulado | Al abrir el garaje | Menos de 500 MB | 366 MB |
| Recorrido del video | iPhone 17e simulado, iOS 27 | Guion automático: inicio, N020 entero, N290, N880, curva 6 entera, radio, ranking, garaje, inicio | Sin errores | Un error (fallo 40), corregido; repetido con 0 errores |
| Actualizar sobre la 0.1.0 | iPhone 18 Pro simulado, iOS 27 | Instalar encima sin borrar | Conserva la partida | Nivel 29, 4.220 monedas, Brisa |
| Toques dobles y salidas a destiempo | Unity en el Mac, N008 | 21 comprobaciones, dos nuevas de toques rápidos | Todas bien | 21 de 21 |

# Versión 0.1.0 · 19 dic 2026

Los fallos que salieron están en `Fallos.md`. «Simulado» = teléfono simulado en el Mac; ninguna prueba es de un teléfono físico.

| Nivel o pantalla | Equipo | Qué se hizo | Se esperaba | Se obtuvo |
|---|---|---|---|---|
| Acceso → N001 | iPhone 18 Pro simulado, iOS 27 | Abrir por primera vez, invitado, radio completa, «Ver el mapa», girar la pieza | El bus llega, +140 y Ruta perfecta | 440 monedas, insignia, 0 errores. Es el video |
| Acceso → N001 | Android 16 simulado, 1080×2400 | Lo mismo, en inglés | Igual, sin «Continuar con Apple» | 440 monedas, insignia, 0 errores en el registro |
| Arranque | iPhone 17e simulado, iOS 27 | Instalar en un equipo limpio y abrir | Escudo sobre azul noche y acceso | Bien con la app firmada en local; sin firma iOS lo deja negro |
| Arranque | Android 16 simulado | Abrir en frío | Escudo sobre azul noche y acceso | Bien |
| N001 | iPhone 18 Pro simulado | Cerrar a la fuerza con la hoja de llegada abierta y volver | El premio sigue y se avisa | 440 monedas y «Tu llegada quedó guardada» |
| N001 | Android 16 simulado | Lo mismo | Igual | Igual |
| N002 | iPhone 18 Pro simulado | Ir a otra app a mitad de nivel y volver | Vuelve en pausa, con los mismos giros | Pausa abierta, 5 giros |
| Radio del N002 | iPhone 18 Pro simulado | Ir a otra app en mitad de la conversación y volver | Sigue donde iba | Bien |
| Acceso, N001, pausa | Android 16 simulado | Botón Atrás | Abre y cierra la pausa; en la llegada va al mapa; en el acceso sale | Bien |
| N001 a N130 y X01 a X10 | Unity en el Mac, a 8× | Robot que toca donde tocaría un dedo, solución mínima | 140 superados, 18.500 monedas, 10 postales y la final | 140 bien, 0 errores (`Niveles.csv`) |
| Llegada y ayudas | Unity en el Mac | Video con premio entero y cerrado antes; +3 giros pagado | Paga una vez; cerrado antes no paga; pide confirmar | 4.920 → 5.060 → 5.200; sin premio; −160 |
| Mapa, garaje, tienda, álbum, final | Unity en el Mac, 1080×2340 | Abrir todo con los siete buses y las once postales | Sin cortes ni vacíos | Bien |
| Pausa | Unity en el Mac | Abrirla en español, inglés y portugués | El texto cabe | Bien |
| Partida completa hasta la llegada | iPhone 18 Pro simulado | Grabar el sonido que sale del juego y medirlo | Música pareja y efectos por encima, sin saturar | −25 dB en la terminal, −18 dB en el viaje, pico 0,84. Medido, no escuchado |

## Toques bruscos: 19 comprobaciones por nivel

Unity en el Mac, versión 0.1.0 · 19 dic 2026. El robot toca varias veces en el mismo cuadro, sale a mitad de un giro y manda la app al fondo.

### N006: 19 de 19 bien

```
seis toques a la misma pieza en un cuadro: un solo giro (1)
dos dedos en dos piezas: un solo giro (1)
Deshacer dos veces: devuelve y cobra una (4->5, kit 3->2, saldo 1000->1000)
Pista tres veces: cobra una (kit 3->2, saldo 1000->1000)
+3 giros dos veces: suma y cobra una (5->8, kit 1->0, saldo 1000->1000)
Pausa dos veces: una ventana (1)
con la pausa abierta el tablero no se mueve
Continuar dos veces: vuelve al nivel
salir al mapa a mitad de giro: al volver el giro esta hecho (8->7)
app al fondo a mitad de giro: giro guardado y pausa abierta
reiniciar a mitad de giro: limite completo (6)
resolver con dobles toques (4)
durante el viaje no se puede girar ni pausar
Saltar dos veces: sale una hoja
el premio se paga una sola vez (1140->1140, nuevo False)
Siguiente dos veces y Mapa: un solo destino (N007)
cuatro pestanas en un cuadro: queda una pantalla entera (PantMapa, 1)
Ajustes cuatro veces: una ventana (1)
sin errores en consola (0)
```

### N033: 19 de 19 bien

```
seis toques a la misma pieza en un cuadro: un solo giro (1)
dos dedos en dos piezas: un solo giro (1)
Deshacer dos veces: devuelve y cobra una (9->10, kit 3->2, saldo 4780->4780)
Pista tres veces: cobra una (kit 3->2, saldo 4780->4780)
+3 giros dos veces: suma y cobra una (10->13, kit 1->0, saldo 4780->4780)
Pausa dos veces: una ventana (1)
con la pausa abierta el tablero no se mueve
Continuar dos veces: vuelve al nivel
salir al mapa a mitad de giro: al volver el giro esta hecho (13->12)
app al fondo a mitad de giro: giro guardado y pausa abierta
reiniciar a mitad de giro: limite completo (11)
resolver con dobles toques (3)
durante el viaje no se puede girar ni pausar
Saltar dos veces: sale una hoja
el premio se paga una sola vez (4780->4920, nuevo True)
Siguiente dos veces y Mapa: un solo destino (N034)
cuatro pestanas en un cuadro: queda una pantalla entera (PantMapa, 1)
Ajustes cuatro veces: una ventana (1)
sin errores en consola (0)
```

## Pruebas automáticas

86 de 86, dentro de Unity (`Pruebas_Unity_2026-12-19.json`) y fuera (`Data/pruebas/probar_nucleo.sh`).

## Anuncios de verdad (1.1.0, 22 dic 2026)

| Prueba | Dónde | Resultado |
|---|---|---|
| Ventana de Apple al abrir, app recién instalada | iPhone 17 simulado | Sale sola, sin tocar nada (tras corregir el fallo 58); no se repite después de contestar |
| Con «no rastree» también hay video | iPhone 17 simulado | Sí |
| Video de energía | iPhone 17 simulado | 45 → 60, «Quedan 2 de 3 hoy», una sola vez |
| Cerrar el juego a mitad del video | iPhone 17 simulado | No paga ni gasta el video del día |
| Comprar energía con monedas | iPhone 17 simulado | 1.440 → 1.140 monedas, 30 → 45 de energía |
| Pregunta del juego antes del primer video | Android emulado | Sale; se eligió «genéricos» |
| Video que dobla las monedas | Android emulado | 440 → 580, una sola vez |
| Sin probar | — | Teléfonos de verdad, compra con cuenta de pruebas |

## Entrada directa con Google (1.1.0, 22 dic 2026)

| Prueba | Dónde | Resultado |
|---|---|---|
| Tocar «Continuar con Google» dos veces seguidas | iPhone 17 simulado y Android emulado | Una sola hoja, la de Google; la página de Unity ya no sale |
| Lo que lee el jugador | Los dos | «Ruta 13», con enlaces a la privacidad y los términos del juego |
| Cancelar en el aviso, en la página y con «atrás» | Los dos | El juego sigue igual, el botón vuelve y se puede abrir otra vez. En Android dice que no se vinculó ninguna cuenta |
| Sin internet | Android emulado | No abre nada y avisa |
| Teléfono sin ninguna cuenta de Google | Android emulado | Google ofrece añadir una |
| Desde la pantalla de entrada y desde Ajustes | Android emulado | Igual en las dos |
| El servidor de cuentas reconoce a Google | Servidor real, con un token falso | Lo rechaza por falso («invalid audience»); a un proveedor sin configurar responde «no existe» |
| Entrar con un Gmail de verdad (lo hizo el dueño) | iPhone 18 Pro simulado, con su partida | Su viaje quedó unido a su cuenta: los mismos 33 niveles y buses, el mismo saldo más las 1.000 monedas del regalo, y su fila en el ranking con el nombre nuevo |

Foto: `Pantallas/1.1.0/google_directo.jpg`. Pruebas automáticas ese día: 133 de 133.

## Todos los niveles se pueden pasar (1.1.0, 22 dic 2026, tarde)

La dificultad no se tocó: al dueño le gusta como está.

| Prueba | Resultado |
|---|---|
| Análisis de los 1.260 tableros | Cada uno tiene una sola solución y le alcanzan los giros. 41 los dan exactos (N001, T081–T100 y T131–T150) |
| El juego entero seguido (`PruebasJuegoEntero`, nueva) | Los 1.260 en el orden en que se abren, con sus giros y la energía de verdad, sin pistas, deshacer ni «+1 giro»; solo se pagan los dos peajes. Nunca falta energía a quien gana. Con los dos paquetes, igual y con 4 giros más |
| Robot dentro del juego: N501–N1000, X10, T076–T150, F063–F100 | 614 de 614 ganados con el mínimo, 0 errores. Con los de las tandas anteriores, los 1.260 |
| Ficha por ficha, con el dedo: T100, T101, N998, N999 | Ganados |
| Maltrato en N008 | 21 de 21 |
| iPhone 17 simulado, con toques | Perder, repetir con doble toque (cobra 5 una vez: 30 → 25), ganar en 3 giros (+140 monedas y +5 de energía), mapa, tienda, garaje y radio: bien |
| Cuenta vinculada como en la 1.0.0 (simulada, en el editor) | El aviso sale solo al llegar al inicio; un doble toque en Google abre una vez; el nivel y las monedas no cambian y no vuelve a salir. **Con una cuenta real de la 1.0.0, sin probar** |
| Tablas reales del ranking | 7 jugadores, sin ClaudeX, cada uno en su puesto |
| Pruebas automáticas | 134 de 134 |
