# Registro de decisiones

| Fecha | Decisión | Por qué |
|---|---|---|
| 2026-12-19 | Proyecto en `~/Documents/Ruta13` y no dentro de «juegos APP NIños» (allí hay un acceso directo) | Las herramientas de Android de Unity rechazan rutas con «ñ» |
| 2026-12-19 | Cámara cenital con proyección oblicua en el tablero | Celdas cuadradas como en el atlas y, a la vez, fachadas y bus con volumen como en el concepto |
| 2026-12-19 | Móviles = losa levantada con marco dorado | Se distinguen también en escala de grises (pág. 18) |
| 2026-12-19 | Sin sombras en tiempo real: oclusión horneada | Regla del dueño en su otro juego; además ahorra batería |
| 2026-12-19 | Nunito (SIL OFL) como tipografía | Cercana a la del concepto y libre para uso comercial |
| 2026-12-19 | Compras, anuncios y cuentas simulados | El encargo deja los cobros y la publicación pendientes de autorización |
| 2026-12-19 | El solucionador guarda los trayectos de cada nivel y solo suma toques | Cada nivel tiene un único trayecto legal; una pista cuesta 0,01 ms y no frena el teléfono |
| 2026-12-19 | «Enlace útil» (sonido y verde) = creció el tramo unido al bus. Encajar lejos del bus se avisa aparte (`Encajo`) | Si sonara con cualquier encaje, dejaría de decir que se va por buen camino |
| 2026-12-19 | «Error» = giro aceptado que no acerca a la solución más corta; deshacer no lo borra | Hacía falta una definición para la tensión de la música (pág. 17). No se muestra ni castiga |
| 2026-12-19 | La pista marca la primera pieza por tocar contando desde el bus, y no se vuelve a cobrar mientras siga marcada | Se entiende mejor que una pieza suelta en mitad del mapa |
| 2026-12-19 | La mejor marca no cuenta los giros deshechos | Deshacer devuelve el giro (pág. 6); si contara, nadie que corrija podría sacar la insignia |
| 2026-12-19 | Guardado con número de serie y SHA-256: al abrir se elige la copia entera más nueva; lo dañado se aparta como `.roto` | Un corte de luz en cualquier paso deja la victoria entera o no la deja; nunca medio premio |
| 2026-12-19 | Se guardan las últimas 8 partidas a medias | Se puede dejar un nivel, repetir otro y volver sin perder giros |
| 2026-12-19 | Reembolso de monedas: se retira lo que quede, sin saldo negativo. De un bus: se retira, salvo que otra compra vigente también lo dé | El documento pide probar el reembolso pero no dice qué hacer. Dejar deuda castigaría a quien quizá no hizo la compra |
| 2026-12-19 | Al elegir entre la copia del teléfono y la de la cuenta, la elegida queda entera y solo se rescatan compras pagadas que le falten, por identificador | Pág. 5: no sumar el kit ni los saldos; pero lo pagado con dinero no se puede perder |
| 2026-12-19 | La copia que subió el mismo teléfono no se trata como conflicto | Si no, pediría elegir cada vez que se abre el juego |
| 2026-12-19 | Postal «final» al completar N130, además de las diez de las rutas X | El documento cierra con una postal de los dos con un café (pág. 9) |
| 2026-12-19 | PROPUESTA, por aprobar: guion de radio (hermana, papá, don Efraín, don Anselmo, Nubia), 33 líneas sueltas y el reverso de las postales escrito por papá | Lo que es del documento va marcado `documento` en `radio.json`; lo demás, `propuesta` |
| 2026-12-19 | La hora de la historia avanza un minuto por nivel: 23:57 en N001, 02:07 al llegar a casa | La imagen del tutorial pasa de 23:57 a 23:58. No limita a nadie |
| 2026-12-19 | Teléfonos en otro idioma arrancan en inglés | Solo hay español, inglés y portugués |
| 2026-12-19 | Mezcla: Garaje y Tienda −6/−16/sil/sil; lluvia −10 dB al resolver, −8 en los últimos giros, −9 en marcha, −14 en pausa y garaje, −6 en los mensajes con lluvia; motor −10 dB | No están en la tabla de la pág. 17; salen de la muestra |
| 2026-12-19 | Percusión fuera tras 24 s sin tocar nada, al empezar el compás | «Si el jugador piensa mucho» no tenía número |
| 2026-12-19 | La salida sube según la pantalla (terminal +11,5 dB; garaje +14,5; radio +15,5; tablero +16; viaje +15), con limitador a −1,5 dBFS | Con +8 dB fijos el juego salía entre −28 y −32 LUFS en la terminal, la radio y el tablero. Los «−16,8 LUFS» anotados antes eran falsos: la simulación copiaba el sonido mono entero a los dos lados (Unity lo reparte, −3 dB), ponía la lluvia a tope y un giro por segundo, y el promedio con compuerta descartaba lo flojo. Ahora, medido por tramo y sin compuerta (simulado con los WAV, pendiente de oírlo en un teléfono): terminal −22,7 LUFS, garaje −23,2, radio de −24,2 a −22,1, resolviendo de −23,7 a −22,2 según la lluvia del capítulo, últimos giros −24,1, viaje −17,8 (−15,9 con las paradas), llegada −17,3. Pico real −1,4 dBTP. El limitador frena 3,4 dB en un instante como mucho y 0,7 dB en los peores 400 ms |
| 2026-12-19 | Cada efecto y el motor tienen su propio nivel (`Niveles` en `Mezcla.cs`) | Los WAV vienen disparejos. Quedan entre 6 y 11 dB sobre la música de su pantalla (giro +8,0; conexión +11,2; campana +7,1; llegada +8,0; monedas +7,7). El motor baja 2 dB para que en el viaje se oiga la música |
| 2026-12-19 | Mientras no haya voces grabadas, las frases escritas no bajan la música; entre frase y frase las cuerdas van a −8 dB y no a −16 | Los −16 dB de la pág. 17 son para dejar sitio a una voz. Sin voz, la radio quedaba casi muda. La fila «Mensaje» no cambia y vuelve a mandar sola al poner `Opciones.HayVoz` en verdadero |
| 2026-12-19 | Nueve efectos de interfaz nuevos, sintetizados (`Data/fuentes/efectos_ui.py`) | El paquete no traía clic, monedas, panel, desbloqueo, compra, error, perilla, bocina ni puerta |
| 2026-12-19 | El mapa es 3D, con la misma cámara del tablero, en vez de una lámina | La carretera de la campaña se ve hecha de lo mismo que se juega y entra en memoria por capítulos |
| 2026-12-19 | La carretera ya unida se enciende como una cinta de luz con un pulso que avanza; los puntos verdes salen al ganar | Con tableros de 7×9 los puntos se confundían con la línea central. La cinta se distingue también en gris |
| 2026-12-19 | Flecha de giro en las piezas solo en el capítulo 1 | Después basta la losa con marco; con 18 flechas el tablero no se leía |
| 2026-12-19 | Un derrumbe en una casilla vacía, uno de cada tres niveles desde el capítulo 2, pegado a la carretera | Pág. 6: «ocupa terreno sin carretera». Es adorno: no cambia máscaras ni reglas |
| 2026-12-19 | Sin ampliación del tablero. La celda entera es sensible y mide 47,9 pt o más desde 360 pt de ancho; en 320 pt baja a 42,6 en 16 niveles | Son teléfonos de 2016. Si se quieren cubrir, hay que añadir ampliar y desplazar (pág. 18) |
| 2026-12-19 | Toda zona de toque llega a 44 pt aunque el dibujo del botón sea menor | El dibujo se queda como en el concepto y el dedo no falla |
| 2026-12-19 | «Subtítulos» aparece encendido y fijo hasta que exista la voz grabada | Hoy la radio solo se lee: apagarlos dejaría la historia muda |
| 2026-12-19 | Radio sin voz sintética | Decisión del dueño en su otro juego: nada que suene a máquina. La pista de voz ya tiene su canal |
| 2026-12-19 | Los fundidos de música se hacen por código (`Sonido/Mezcla.cs`) y no con estados del AudioMixer | Mismos tiempos de la pág. 17 y se pueden probar sin abrir Unity |
| 2026-12-19 | Sin prefabs: los modelos se montan por código desde `CatalogoArte` | Un solo menú actualiza todo tras cada exportación de Blender |
| 2026-12-19 | Si se ganó un bus o una postal, «Siguiente» lo enseña primero y luego avanza | Antes se podía perder de vista tocando rápido |
| 2026-12-19 | Movimiento reducido apaga lluvia, luciérnagas, bruma, halos que titilan, monedas que vuelan y volteos | Pág. 5 |
| 2026-12-19 | Una pista pagada sigue marcada hasta que su pieza queda en su sitio; pedir otra mientras tanto repite esa, gratis | Nunca cobrar dos veces la misma ayuda (pág. 20) |
| 2026-12-19 | «Ahora no» ante dos copias de la cuenta: al vincular sale de la cuenta; si ya estaba vinculada, no sube nada y vuelve a preguntar al reabrir el juego | No borrar el avance de nadie sin que lo decida |
| 2026-12-19 | Las señales sonoras de la pág. 9 se hacen con las capas y efectos del paquete; solo el río es nuevo (`Data/fuentes/rio.py`) | El paquete no traía sonidos por capítulo. Falta escucharlas |
| 2026-12-19 | Al cruzar de norte a sur bajo el paso elevado, el bus se ve por encima | El techo es más alto que el puente; esconder el bus confundiría más que esa licencia |
| 2026-12-19 | Una marca menta en la esquina de las piezas que ya están unidas a la ruta, hasta que se gana | La luz de los faros sola no bastaba para ver hasta dónde llega el camino en los tableros grandes |
| 2026-12-19 | Lo que no se mueve del tablero y del mapa se une en una sola malla al montarlo (`Juntar.cs`) | 748 → 462 llamadas de dibujo en N126 y 252 → 103 en el mapa, con la misma imagen |
| 2026-12-19 | «Continuar con Apple» no sale en Android | Apple no da inicio de sesión del sistema ahí; con Google y el invitado basta |
| 2026-12-19 | Pantalla de arranque: el escudo sobre azul noche, igual en las dos plataformas | Sin ella se ve gris o negro mientras carga |
| 2026-12-19 | Fuera el paquete de compras de Unity (`com.unity.purchasing`) hasta que se autoricen los cobros | Nada lo usaba y hacía que el APK pidiera el permiso de cobro de Google. Se vuelve a poner al conectar las tiendas |
| 2026-12-19 | Apagada la estadística de hardware de Unity (`submitAnalytics`) | Nada sale del teléfono sin avisar |
| 2026-12-19 | La zona de toque mínima se calcula con los puntos de cada teléfono, no con un número fijo | 44 pt también en pantallas de 360 y de 320 pt de ancho |
| 2026-12-20 | Todos los tableros se rehicieron: una sola solución, todas las losas se usan y el bus pasa por la gente en orden | El dueño ganó 26 de 28 niveles con el mínimo de giros: «es como para niños». Los comprueba un buscador aparte |
| 2026-12-20 | Fácil de N001 a N005 (10 giros de media); de N011 a N020 ya son 17, de N051 a N100, 29, y al final 44. Paradero en N003, casita en N005, río en N008, cruce en N014, glorieta en N018, losa doble en N022 y amarradas en N040 | Pedido del dueño: suave los cinco primeros y que se note después del 10 |
| 2026-12-20 | Margen de giros: 8 sobre el mínimo hasta el 130 y 6 después (4 al cerrar capítulo); en La curva 32, 2 hasta la 80 y ninguno en las últimas veinte | En la historia deja equivocarse; en la curva, dos errores ya es perder (pedido del dueño) |
| 2026-12-20 | El giro sigue siendo siempre hacia la derecha en la historia; en la curva se toca la losa y se elige el lado | Así la historia sigue siendo de un toque y lo difícil queda en la curva |
| 2026-12-20 | 1–130 gratis con final completo; peajes de 4.900 COP en 131, 301 y 701 | Idea del dueño. El 130 cierra la historia del papá: nadie queda a medias por no pagar |
| 2026-12-20 | Tres «deshacer» gratis en cada nivel y un morral de 4.900 COP (10 pistas, 30 deshacer, 10 «+3») | Pedido del dueño. Los precios y cantidades quedan para su revisión |
| 2026-12-20 | Modo de terror: «La curva 32», con cuaderno de cien hojas y trece nombres | Sale de algo que ya estaba en la historia: papá enseñó a contar 31 curvas |
| 2026-12-20 | Guion nuevo (338 mensajes, 100 hojas, 5 postales): propuesta | Pendiente de que el dueño lo apruebe |
| 2026-12-20 | Ranking con nombres de ejemplo rotulados | El servicio real necesita una cuenta en la nube; no se crea sin permiso |
| 2026-12-20 | Dos buses nuevos: Carnaval (6.000 monedas) y Espanto (se gana al pasar T050) | Pedido del dueño: «otras dos skins bien llamativas» |
| 2026-12-20 | En la llegada la gente se baja y saluda frente a la casa | Cierra lo que empezó en cada paradero |
| 2026-12-20 | En el mapa la neblina deja ver lo que hay detrás de los peajes | Que se antoje lo que sigue en vez de taparlo |
| 2026-12-20 | Los toques seguidos hacen fila (hasta cuatro) en la historia; en la curva 32 no | En la historia se perdían toques. En la curva cada movimiento se piensa y uno de más hace perder |
| 2026-12-20 | Una frase suelta de la radio se da por oída al verla en la lista | En la fila se lee entera; si no, el contador nunca bajaba |
| 2026-12-20 | 0.2.1: si el camino llega a la casa pero no es, se avisa y se queda avisado | Pedido del dueño en el nivel 29: «que no se quede quieto». Tarjeta abajo con **cuántas** fichas están mal acomodadas y por qué (carretera sin usar, gente esperando, otro orden), orilla de la pantalla y carretera en rojo, el bus amaga con salir, sonido y vibración |
| 2026-12-20 | El aviso nunca señala cuál ficha es: se pinta de rojo la ruta entera | Pidió que no fuera «como tal una pista»; cuáles solo lo dice la Pista |
| 2026-12-20 | La tarjeta se queda entera si debajo del tablero hay sitio; si no, a los 5 segundos se recoge en una pastilla («1 ficha mal») | En tableros altos tapaba la última fila |
| 2026-12-20 | En La curva 32 sale igual, también con el número | Las jugadas están contadas: saber cuántas no las regala |
| 2026-12-20 | 0.3.0: para entrar al ranking hay que vincular la cuenta y después ponerse un nombre | Pedido del dueño: que el perfil quede guardado. La pantalla lo explica en tres pasos |
| 2026-12-20 | Ponerse el nombre y cambiarlo una vez es gratis; desde el segundo cambio, 1.000 monedas, con una pregunta antes de cobrar | Pedido del dueño («unas 1.000 moneditas»). Escribir el mismo nombre no cobra |
| 2026-12-20 | Fuera los veinte nombres de ejemplo. Queda un solo perfil, **ClaudeX**, con la marca que de verdad ganó el robot tocando la pantalla (`Data/claudex`) | Pedido del dueño: «como el progreso de alguien», para que den ganas de pasarlo. Nunca una marca inventada |
| 2026-12-20 | «Hasta el mar» (131–300) es gratis. La caseta sigue ahí, dice «Gratis» y se toca para subir la talanquera | Pedido del dueño. No es una compra: no pasa por la caja ni se restaura. Los otros dos peajes siguen a 4.900 |
| 2026-12-20 | Cincuenta curvas más (101–150), gratis. Los trece nombres siguen cerrando en la 100; las nuevas llevan a cada uno a su casa y tienen su propio final | El final de la 100 gustó y no se toca. De la 141 en adelante amanece |
| 2026-12-20 | Historia nueva: **Ruta 3013**, cien niveles gratis. Se abre al ganar el nivel 20 | Pedido del dueño. En el 20 ya se sabe jugar; quien iba más adelante la encuentra abierta |
| 2026-12-20 | Pieza nueva en 3013: hoyos negros por parejas del mismo color; el bus entra por uno y sale por el otro | Da niveles distintos con las mismas reglas. Los 1.260 tableros siguen teniendo una sola solución |
| 2026-12-20 | En 3013 se recogen piezas y cada nivel deja un «registro» del libro de turnos; cada diez, una parte de la máquina | «Recolectar información y materiales para volver al pasado» |
| 2026-12-20 | Los registros van hacia atrás en el tiempo y el final deshace todo menos una tuerca | Así la historia principal no tiene que nombrar lo que pasó |
| 2026-12-20 | Siete vehículos nuevos: Manigua 3.500, Paletero 5.000, Trasnocho 7.500, Greca 9.000, Batiscafo 10.500 y Rugido 12.000 monedas; Tuerca se gana en el salto 50 | Pedido del dueño: «que no sean tanto bus». Ninguno cambia las reglas. **Precios para su revisión** |
| 2026-12-20 | Los 550 niveles gratis de los tres viajes pagan 88.000 monedas y los diez buses de monedas valen 62.300 | Nadie tiene que pagar para tenerlos todos, aunque gaste en ayudas |
| 2026-12-20 | La radio tiene tres pestañas: Radio, La curva 32 y Ruta 3013 | Pedido del dueño: cada historia con lo suyo y todo como está |
| 2026-12-20 | Música propia de 3013 con la misma partitura y las cuatro notas de siempre (`Data/fuentes/musica_futuro.py`) | Que se sienta lejos y conocido a la vez |
| 2026-12-20 | Cuenta con Unity Player Accounts: un solo proyecto de Unity Cloud propio («Ruta13») y su página segura con Google, Apple y correo | El dueño autorizó el servicio real («Sí, créalo»). Entrar directo con Google o Apple sin esa página exige registrar la app en Apple y en Google con las llaves de firma, que llegan con la publicación (no autorizada) |
| 2026-12-20 | Las tablas son `keepLatest` y el juego no deja bajar a nadie | Con `keepBest` un cambio de nombre o de bus no se guarda si los niveles no suben (pasó en Pixel Blox) |
| 2026-12-20 | Los invitados no entran a ningún servicio | Así no se crean jugadores vacíos en la nube; el ranking igual pide cuenta vinculada |
| 2026-12-20 | Las partidas de prueba del editor siguen con los servicios simulados | Que nada de las pruebas salga en el ranking real; ClaudeX es la única excepción, a propósito y con su marca real |
| 2026-12-20 | Antes de borrar una cuenta, sus filas quedan sin nombre y con 0 puntos | Unity no las quita al borrar el jugador (medido) y el cliente no puede borrarlas; al fondo y sin nombre no se ven ni corren el puesto de nadie |
| 2026-12-22 | El oro de los 10 minutos es un regalo y no un pago por valorar | Las dos tiendas lo prohíben y pueden quitar el juego; además no avisan quién calificó |
| 2026-12-22 | Repetir gasta energía solo si ya se giró alguna ficha; retomar es gratis | Entrar y salir sin jugar no debe costar |
| 2026-12-22 | Los paquetes suman: con los dos hay +2 giros | Cada paquete promete su +1 |
| 2026-12-22 | Los productos viejos (`monedas900`, `monedas2000`, `monedas4500`, `morral`) dejan de venderse, pero se entregan con las cantidades nuevas si llega una compra | Puede haber compras pendientes de la 1.0.0 |
| 2026-12-22 | Los videos quedan apagados mientras no estén las claves | Un botón que no hace nada es peor que uno apagado |
| 2026-12-22 | Los dos paquetes dan +2 giros por nivel (antes +1) y se suman: +4 con los dos | Pedido del dueño. Un solo número por paquete en `economia.json` (`giros`); si se compra con el nivel a medias, los suma ahí mismo |
| 2026-12-22 | Cerrar sesión deja el teléfono en cero y siempre se reinicia al cambiar de cuenta | Pedido del dueño, como en Pixel Blox. Es lo único que impide copiar un viaje de cuenta en cuenta |
| 2026-12-22 | Entre el viaje del invitado y el que ya tiene la cuenta, manda el de la cuenta | Si el invitado pudiera pisarlo, un toque borraría meses de juego. Se avisa antes y cancelar lo conserva |
| 2026-12-22 | El mínimo de versión se lee de un archivo en la web del juego y no de Remote Config | Se cambia sin tocar los servicios de Unity y sin que haya sesión abierta |
| 2026-12-22 | Proyecto de Google Cloud propio (`ruta-13`), en producción y sin logo | Pedido del dueño («Sí, créalo»; también aceptó la política de datos de Google). Aparte de Pixel Blox. Con logo, Google exige una verificación que tarda; sin él entra cualquiera desde ya |
| 2026-12-22 | ClaudeX fuera del ranking | Pedido del dueño: es la cuenta de pruebas y tapaba el primer puesto a los jugadores de verdad. Reemplaza lo decidido el 20 y el 22 dic |
| 2026-12-22 | La dificultad no se toca | El dueño: «la dificultad me gusta como está, quedó bien competitivo» |
| 2026-12-22 | El recordatorio diario también le sale a quien entró por la página de la 1.0.0 | Ya hay jugadores así en el ranking; sin tocar Google o Apple una vez, en otro teléfono no volverían a su viaje |
