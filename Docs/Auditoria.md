# Auditoría de cumplimiento

Documento maestro (págs. 1–22) y `LEEME_CLAUDE.md` contra el código del 19 de diciembre de 2026 a las 22:40.
Las rutas son relativas a `Assets/Ruta13/Scripts/` salvo que se diga otra cosa. Versión 0.1.0.

**Cómo se comprobó.** Todas las filas que estaban en «Parcial» o «Falta» se volvieron a mirar en el código, con las líneas de ahora. Las que ya cumplían conservan el archivo, sin número de línea si el archivo cambió después. «**Simulado**» = funciona con la tienda, los anuncios o la cuenta de mentira: **no** está probado con los de verdad. Nada de esta tabla viene de un teléfono físico.

## Resumen

| Cumple | Parcial | Falta | Pendiente externo | Total |
|---|---|---|---|---|
| 107 | 8 | 1 | 8 | 124 |

- **El recorrido principal y las reglas están completos**: acceso, llamada, N001, ayudas, llegada, mapa, radio, garaje, tienda simulada, postales y final.
- **Los 29 fallos están corregidos.**
- **Lo que la pág. 20 no deja publicar** —pérdida de progreso (1) y cobro duplicado (2 y 3)— está corregido y con pruebas. Falta repetirlo con las tiendas y las cuentas reales.
- **De las 9 filas abiertas, cuatro son decisiones** anotadas en `Docs/Decisiones.md` que esperan el sí del dueño: flecha solo en el capítulo 1, sin ampliación del tablero, mezcla por código y sin prefabs.
- **Lo que queda por hacer aquí**: el primer commit, que espera tu permiso.

**Lo que los robots demuestran y lo que no.** `Docs/Niveles.csv` tiene los 130 niveles de historia y las 10 rutas X: todos con los giros mínimos y sin errores; N130 termina con 18.500 monedas, igual que el perfil «Sin ayudas» de la pág. 11. El robot de maltrato pasó sus 19 comprobaciones: toques dobles, dos dedos, salir a mitad de giro, app al fondo, premio una sola vez. Los dos tocan por donde tocaría un dedo, pero en el editor: no dicen nada de la fluidez, la batería ni el sonido en un teléfono.

## Fallos

Del más grave al más leve. «Dónde» y «Cómo se repite» valen para la versión que tenía el fallo; «Estado» es lo que hay ahora en el código. «Con proveedor real» = con los servicios simulados solo se ve si se prepara el caso.

### Graves

| # | Fallo | Dónde | Cómo se repite | Estado | Cuándo | Cómo se vio |
|---|---|---|---|---|---|---|
| 1 | **Con la misma cuenta en dos teléfonos, el que pasa a segundo plano borra el avance del otro sin preguntar.** | `Servicios/Cuenta.cs:128-132`, `Servicios/Central.cs:57-61`, `Juego/Arranque.cs:41-45` | Cuenta con 40 niveles en la nube; un segundo teléfono vinculado con 5 pasa a segundo plano. La nube queda en 5. `Respaldar` sube sin comparar y nadie llama a `Comparar` al abrir. | **Corregido.** Nunca se sube encima de una copia que este teléfono no conozca (`HayConflicto`), y `Arranque.cs:58,68,70,72` compara al abrir, al volver y al recuperar la red, y abre la ventana. Pruebas: `DosTelefonosConLaMismaCuentaNoSePisan`, `SiOtroTelefonoSeAdelantaNoSeSubeEncima`. | Con proveedor real | Ejecutado |
| 2 | **La misma pista se cobra dos veces, y la ya pagada desaparece al volver al nivel.** | `Juego/Tablero.cs:236` contra `Nucleo/Intento.cs:141`; `Juego/Tablero.cs:53,61` | (a) N031: pagar una pista, girar **otra** pieza y tocar Pista: cobra otra vez (100 monedas, o una gratis) por la misma celda (20), que seguía iluminada. (b) Pagar una pista, salir al mapa y volver: la marca ya no se ve, y al tocar Pista solo dice «gira la pieza marcada». | **Corregido.** La marca dura hasta que esa pieza queda en su sitio, también al deshacer, al girar una pieza que pide dos y al volver al nivel (`Tablero.cs:59,256`). Pruebas: `LaMismaPistaNoSeCobraDosVeces`, `LaMarcaDuraHastaQueLaPiezaEncaja`. | Ahora | Ejecutado |
| 3 | **Un paquete de monedas en «Procesando» se puede volver a comprar.** | `Servicios/Tienda.cs:119-120`, `Pantallas/PantTienda.cs:45-46` | Comprar 900 con pago pendiente y tocar otra vez la tarjeta: se abre otra compra. Al confirmarse las dos entran 1.800. La pág. 13 pide esperar. | **Corregido.** `SePuedeComprar` mira primero `Procesando`, y el aviso ya dice que el pago está en trámite. Prueba: `LoQueEstaEnTramiteNoSeVuelveACobrar`. | Con proveedor real | Ejecutado |
| 4 | **El mapa lanza una excepción en cada cuadro después de un deslizamiento con impulso.** | `Pantallas/PantMapa.cs:17`; `ProjectSettings.asset:879` (`activeInputHandler: 1`) | Deslizar el mapa y soltar con el dedo en movimiento. `Input.GetMouseButton` no existe con solo Input System: `InvalidOperationException` en cada cuadro, antes de mover y de frenar. La inercia no funciona y el error sigue hasta volver a tocar el mapa. | **Corregido.** Bandera propia `abajo` (`PantMapa.cs:13-17`). | Ahora | Código |
| 5 | **Elegir la copia de la cuenta deja detrás la pantalla del viaje anterior, que escribe en el perfil nuevo.** | `Pantallas/VentAjustes.cs:19,23`; `Pantallas/PantInicio.cs:61-62`; `Pantallas/PantNivel.cs:25` | Nivel 21 abierto → Pausa → Ajustes → vincular → quedarse con la copia que va por N004. La partida de atrás sigue viva: al ganarla, N021 queda superado y paga 140 en un perfil donde no estaba abierto. | **Corregido.** `VentAjustes` vuelve a Inicio y `Partida.Vigente` impide que un nivel abierto escriba en el perfil nuevo. Prueba: `ElNivelAbiertoNoEscribeEnOtroPerfil`. | Con proveedor real | Ejecutado |
| 6 | **Las compras que se resuelven más tarde no avisan ni actualizan la tienda.** | `Pantallas/PantGaraje.cs:104-105`; `Juego/Arranque.cs:38` | Compra pendiente: el manejador se da de baja con el primer resultado («Procesando»). La entrega, la anulación o el reembolso posteriores no tienen quien los escuche; el bus llega sin aviso y la tarjeta sigue en «Procesando» hasta salir y volver. | **Corregido.** Suscripción única en `Arranque.cs:58`; avisa y repinta la pantalla. Prueba: `LasComprasTardiasSiempreAvisan`. | Con proveedor real | Código |
| 7 | **El bus de N013 o la postal de una ruta X se pierden de vista con un «Siguiente» rápido.** | `Pantallas/HojaLlegada.cs:31-32`, `:54`, `:57`, `:29` | Ganar N013 y tocar «Siguiente» antes de 1,7 s (X: 1,2 s). `Cerrar()` borra la llegada pendiente: «Brisa es tuyo» no vuelve a salir. Si el toque es justo antes, la ventana se abre sobre la pantalla siguiente. Lo ganado sí queda guardado. | **Corregido.** «Siguiente», Mapa y Repetir enseñan primero el premio y luego avanzan (`HojaLlegada.cs:44-45`). | Ahora | Código |

### Medios

| # | Fallo | Dónde | Cómo se repite | Estado | Cuándo | Cómo se vio |
|---|---|---|---|---|---|---|
| 8 | El premio del video que llega tarde, con la hoja de llegada abierta, sube el saldo sin decir nada y deja el botón ofreciendo otros 140. | `Pantallas/Puentes.cs:26-27`, `Juego/Arranque.cs:38`, `Pantallas/HojaLlegada.cs:64` | Cerrar el video sin premio y que el premio llegue después. Al tocar otra vez, `Ver` devuelve falso y sale «Ahora no hay videos». No hay doble abono. | **Corregido.** La hoja escucha `Video.Abonado` mientras vive (`HojaLlegada.cs:32,75`). | Con proveedor real | Ejecutado |
| 9 | Con la historia terminada y una ruta extra elegida, Inicio dice «Jugar • Nivel 5» y abre X05. | `Pantallas/PantInicio.cs:61-62` | Terminar N130, tocar X05 en el mapa y volver a Inicio. En las X, `Numero` es el capítulo. | **Corregido.** En las rutas X el botón usa `nivel.extra` (`PantInicio.cs:64`). | Ahora | Ejecutado |
| 10 | El mapa y el tablero se ven juntos unos 0,35 s al entrar a un nivel desde el mapa. | `Pantallas/PantMapa.cs:45` | Mapa → Jugar. La pantalla nueva ya montó el tablero en el origen y `mapa` sigue activo hasta destruirse; en el capítulo 1 se enciman. | **Corregido.** El mapa se apaga en `AlSalir` (`PantMapa.cs:46`). | Ahora | Código |
| 11 | La tensión musical sigue sonando después de Deshacer o de +3 giros. | `Pantallas/PantNivel.cs:119-128`; `Sonido/Mezcla.cs:125-131` | Con un error y 2 giros entra la tensión; pedir +3 (quedan 5) y quedarse quieto: continúa hasta el próximo giro. | **Corregido.** `PantNivel.Aplicar` llama a `Suena.Quedan` después de cada ayuda. | Ahora | Código |
| 12 | El mapa siempre vuelve al próximo nivel pendiente y no a donde estaba el jugador (pág. 5 lo pide). | `Pantallas/PantMapa.cs:28,40,45` | Elegir N004 yendo por N060, ir a Garaje y volver al mapa. `PosicionMapa` se guarda y nadie la lee. | **Corregido.** `PantMapa` abre en `Perfil.PosicionMapa`. Prueba del guardado: `ElMapaSeAbreDondeEstaba`. | Ahora | Código |
| 13 | Tocar el diálogo antes de 0,55 s se salta la primera frase de la radio. | `Pantallas/PantLlamada.cs:28,32,44` | Entrar a una conversación y tocar el cuadro enseguida: `Proxima` corre dos veces. En un mensaje de una sola frase sale «Continuar» mientras todavía se escribe. | **Corregido.** Si el toque ya arrancó la conversación, la espera no hace nada (`PantLlamada.cs:28`). | Ahora | Código |
| 14 | El final de N130 suena antes de su silencio, y la respuesta musical sale dos veces. | `Pantallas/PantNivel.cs:153`, `Pantallas/PantFinal.cs:20-22` | Ganar N130: campana y música de terminal al frenar, luego silencio, frases y otra vez la campana. La pág. 9 pide motor apagado, medio segundo de aire, el saludo y entonces resolver. | **Corregido.** Al frenar en N130 ya no suena la campana y la música resuelve al terminar el saludo. El silencio dura 1,1 s (0,5 en `PantNivel.cs:158` y 0,6 en `PantFinal.cs:20`); la pág. 9 pide medio segundo. Prueba: `ElSilencioDelFinalSeCallaDelTodo`. | Ahora | Código |
| 15 | Si la app se cierra durante el final, no se vuelve a ver. Tampoco se puede saltar. | `Pantallas/PantInicio.cs:69-70`, `Pantallas/PantFinal.cs:24` | Ganar N130 y cerrar la app en las frases: al abrir solo sale el aviso y la postal. | **Corregido.** Inicio abre el final si quedó pendiente (`PantInicio.cs:78`) y hay botón Omitir. | Ahora | Código |
| 16 | En Android no vibra nunca. | `Pantallas/Puentes.cs:59-63`; no hay `AndroidManifest` propio ni `Handheld.Vibrate` | Cualquier giro en un Android. `vibrate()` sin el permiso `VIBRATE` da `SecurityException` y el `catch` la oculta. | **Corregido.** `Editor/PermisosAndroid.cs` añade `VIBRATE`; comprobado dentro del APK. Falta sentirlo en un teléfono. | En Android | Código |
| 17 | Garaje → Probar → Volver deja el garaje como si se viniera de la tienda. | `Pantallas/PantGaraje.cs:56,58,65,91,133` | Hacer ese recorrido: la barra marca Tienda, aparece la flecha y Atrás lleva a Tienda. | **Corregido.** `PantGaraje.D` lleva el bus, de dónde se vino y el giro. | Ahora | Código |
| 18 | Reiniciar cambiará el bus equipado por el de Ruta 13. | `Pantallas/PantNivel.cs:138` contra `Juego/Arranque.cs:57`; `Juego/BusVista.cs:13` | `Montar` recibe `"brisa"` y no `"Brisa"`, no encuentra el modelo y usa el de reserva. No se nota hoy porque solo existe `Bus_Ruta13`. | **Corregido.** `Datos.ModeloDe(Datos.P.Equipado)` en todas partes. | Cuando lleguen los otros buses | Código |
| 19 | Cada nivel y cada reinicio dejan mallas y materiales que nadie libera: unas 2 mallas y 14–16 materiales por nivel. | Mallas: `Juego/Tablero.cs:61,165`, `Juego/Ambiente.cs:66,122`. Materiales nuevos (`Formas.Luz`, `new Material`): `Juego/Tablero.cs:117,157`, `Juego/BusVista.cs:24,39`, `Juego/Ambiente.cs:127,133,140,151,160`, `Pantallas/MapaMundo.cs:27`, `Pantallas/PantGaraje.cs:27`, `Pantallas/PantLlamada.cs:61`, `Pantallas/PantInicio.cs:65` | Jugar varios niveles seguidos con el Memory Profiler. Casi todos llevan `HideAndDontSave` o `DontSave`: ni cambiar de escena los suelta. | **Corregido.** Materiales en caché o soltados al quitar el escenario (`Ambiente.Quitar`) y `SueltaMalla` en recorrido, terreno, mapa y mallas unidas. Falta confirmarlo con el medidor de memoria. | Ahora | Código |
| 20 | El tablero sigue trabajando, invisible, fuera del nivel. | `Juego/Tablero.cs:306`; `VerTablero(false)` solo en `PantMapa.cs:25` y `PantGaraje.cs:56` | Nivel → conversación de capítulo, → Tienda por falta de saldo o → Final: rehace la malla de la línea en cada cuadro. En el Garaje pintan dos cámaras con posprocesado (`PantGaraje.cs:25,53`). | **Corregido.** `Navegador.Fin` y `PantGaraje.Lista` apagan el tablero y su cámara al terminar la transición. | Ahora | Código |

### Leves

| # | Fallo | Dónde | Cómo se repite | Estado |
|---|---|---|---|---|
| 21 | «Subtítulos» en Ajustes no hace nada. | `Pantallas/VentAjustes.cs:16`, `Servicios/Ajustes.cs:52` | Apagarlo: la radio sigue igual, nadie lee el valor. | **Corregido.** Mientras no haya voz grabada, el interruptor queda encendido y fijo, y al tocarlo explica por qué. |
| 22 | Textos que se encogen hasta no poderse leer (medidos a 375 pt de ancho). | `Ventanas.cs:42,46` «Los 3 giros extra ya se usaron…» ≈ 7 pt y en portugués se sale 4 u; `PantNivel.cs:148` «Saltar recorrido» 6,7 pt (EN 8,3 · PT 7,3); `PantRadio.cs:22` Nuevo / Sin oír 7–8,6 pt; `PantTienda.cs:39` «Conéctate para ver el precio» 9 pt | Abrir esas pantallas en los tres idiomas. | **Corregido.** Textos acortados en los tres idiomas y cajas más grandes: ninguno de estos baja de 10 pt a 375 pt de ancho (calculado con la fuente). |
| 23 | Un aviso se dibuja encima de la frase de radio. | `Pantallas/Navegador.cs:78,80,91` | Nivel con frase suelta (1,3 s) y tocar una pista que no cabe: los dos van a −150. | **Corregido.** Si hay frase de radio, el aviso baja 150 u (`Navegador.cs:87`). |
| 24 | Doble chasquido y doble vibración. | `PantLlamada.cs:24` con `Suena.cs:27`; `PantNivel.cs:102` con `Suena.cs:19`; `PantNivel.cs:28` con `Suena.cs:20` | Abrir la radio; girar; pasar por una parada. | **Corregido.** El chasquido y la vibración salen solo de `Suena`. |
| 25 | El peso 700 no existe: cae en la fuente por defecto y repite `Resources.Load` en cada texto. | `UI/Kit.cs:14-18`; `Resources/Fuentes` solo trae 600, 800 y 900 | Cualquier `Kit.Texto(…, 700)`. | **Corregido.** `Nunito-700 SDF` existe y `Kit.Fuente` guarda lo que carga. |
| 26 | En Android, Atrás no hace nada en Inicio ni en Acceso. | `PantInicio.cs:35-66` (sin `Atras`), `Navegador.cs:24,100` | Gesto de volver en Inicio. | **Corregido.** El juego pasa a segundo plano (`Opciones.AlFondo`). Comprobado en Android 16 simulado, según `Docs/Fallos.md`. |
| 27 | Al cambiar el tamaño de la ventana (plegables, pantalla partida) la interfaz y el tablero no se recalculan. | `Juego/Arranque.cs:36` (una sola vez, en `Awake`) y `:67-71`; `ProjectSettings.asset:78` (`androidResizeableActivity: 1`) | Abrir un plegable durante un nivel. | **Corregido.** `Arranque.Update` vuelve a medir y a encuadrar. |
| 28 | Toda la interfaz se rehace en cada cuadro donde hay halos, lluvia u onda de voz. | `UI/EfectosUI.cs:37,96`; un solo `Canvas` (`Juego/Arranque.cs:35`) | Profiler en Inicio o Radio: `SetVerticesDirty` en cada `Update`. | **Corregido.** Los efectos van en un `Canvas` aparte (`Kit.Aparte`). |
| 29 | Restaurar y vincular no se bloquean mientras responden. | `PantTienda.cs:61`, `VentAjustes.cs:19,33`, `VentAjustes.cs:62` (sí lo hace `PantInicio.cs:51`) | Con respuesta lenta, tocar dos veces: dos avisos al restaurar; un segundo «Elegir» da un error falso. | **Corregido.** Restaurar, Vincular, «Elegir» y «Ahora no» se apagan hasta que la cuenta responde. Sin probar con una cuenta real lenta. |

**Para conectar los proveedores reales.** La hoja de llegada ya usa `Video.Ofrecer(l)`, que comprueba carga, primera vez y guardado. Queda `Suena.Anuncio(true)`: solo lo llama el video de mentira (`Ventanas.cs:57,60`) y hay que llamarlo alrededor del anuncio de verdad.

## Tabla de cumplimiento

«Pendiente externo» = necesita un teléfono, una cuenta de tienda, una persona o una autorización que hoy no existe. El número entre corchetes remite a «Fallos»: todos corregidos menos el 29.

### Acceso, llamada y tutorial

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 5 | Entrar como invitado, con Google o con Apple | Cumple | `Pantallas/PantInicio.cs`; Apple según `Ofrece` | **Simulado** |
| 5, 13 | Acceso real con Google y Apple | Pendiente externo | `Servicios/Cuenta.cs` | Credenciales y proveedor real |
| 4, 5 | Acceso → llamada de las 23:57 → N001 | Cumple | `Juego/Arranque.cs`, `PantInicio.cs`, `PantLlamada.cs` | [13] |
| 5 | Omitir la llamada y poder oírla después en Radio | Cumple | `PantLlamada.cs`, `Servicios/Radio.cs:66-78` | — |
| 4 | La cámara baja de la radio al tablero | Cumple | `PantLlamada.cs` (`Paso.Bajar`, 0,75 s) | — |
| 4 | N001: un toque gira 90° a la derecha, se iluminan los extremos y se oye el encaje | Cumple | `PantNivel.cs`, `Juego/Tablero.cs` | — |
| 4 | El bus recorre la ruta y espera frente a la casa | Cumple | `Juego/Tablero.cs`, `Juego/Ambiente.cs` | — |
| 4 | La hora cuenta la historia sin límite de tiempo | Cumple | `Pantallas/Puentes.cs` | — |
| 8 | Instrucción al descubrir puentes, paradas y cruces, también en las rutas X | Cumple | `PantNivel.cs` | — |
| 4, 9 | Subtítulos en la llamada | Cumple | `PantLlamada.cs` | — |
| 6 | El derrumbe ocupa terreno sin carretera y la historia explica el desvío | Cumple | `Juego/Tablero.cs:56,67` (`DerrumbeDe`), `Pantallas/PantNivel.cs:45` (`tutorial.derrumbe`), radio y mapa | Visto en la captura de N126. Es adorno: no cambia las reglas |

### Tablero y reglas

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 6 | Giro de 160 ms; mientras gira no se acepta otro | Cumple | `Juego/Tablero.cs`, `PantNivel.cs` | — |
| 6 | Pieza fija: tiembla, no cobra | Cumple | `PantNivel.cs`, `Juego/Tablero.cs` | — |
| 6 | El último giro gana antes de declarar que no quedan | Cumple | `PantNivel.cs`, `Nucleo/Intento.cs:130-146` | — |
| 6, 7 | Paradas en orden; puentes fijos; en el cruce se sigue de frente | Cumple | `Nucleo/Trazador.cs`; `Tests/EditMode/PruebasNucleo.cs:88,254` | — |
| 7 | N126: 16 toques, sobran dos, visita 51, 55 y 3, cruza 54 y 36 | Cumple | `PruebasNucleo.cs:88-110` | El robot lo ganó tocando la pantalla: 16 giros, quedan 2 |
| 19 | Índices, máscaras y bordes como en el contrato de datos | Cumple | `Nucleo/Nivel.cs`, `PruebasNucleo.cs:68,202` | — |
| 19 | Comprobar la ruta que de verdad conectó el jugador | Cumple | `Juego/Tablero.cs` (viaja por `Intento.Trazo.Camino`) | — |
| 3 | Reconocer bus = salida, pieza con flecha = tocar, bandera = llegada | Parcial | `Juego/Tablero.cs:235` | A propósito y anotado en `Docs/Decisiones.md`: la flecha solo sale en el capítulo 1; después lo dice el marco dorado. Falta el sí del dueño |
| 16 | La carretera conectada se ve en verde y con puntos | Cumple | `Juego/Tablero.cs` | — |
| 18 | Bus, meta, piezas jugables y paradas se distinguen por su forma, en gris | Cumple | Capturas `Docs/Pantallas/n001g.png` y `n126g.png` | En N126 el bus se ve pequeño |
| Encargo | No depender del color para saber si una pieza ya encajó | Cumple | `Juego/Tablero.cs:46,235` (`mVisto`, `Formas.Visto`) | Marca de visto en la esquina de la pieza ya unida |
| 3 | Montañas con menos contraste; carreteras despejadas | Cumple | `Juego/Ambiente.cs` | Visto en capturas de N001 y N126 |
| Encargo | Celdas de 44 pt | Parcial | `Juego/Arranque.cs:93`; cálculo de los 140 niveles en siete tamaños | 47,9 pt o más desde 360 pt de ancho. En 320×568 baja a 42,6 en 16 niveles: N118–N130 y X08–X10 |
| 18 | Ampliar y desplazar si la pieza queda pequeña | Falta | — | A propósito y anotado en `Docs/Decisiones.md`. Solo haría falta en ese 320×568 (iPhone SE de 2016, que iOS 15 admite). Alternativa: pedir iOS 16 |

### Ayudas, pausa y final del intento

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 10 | Kit de 3 pistas, 3 deshacer y 1 de +3, una vez por perfil; 300 monedas | Cumple | `Resources/Datos/economia.json`, `Servicios/Economia.cs:95-98`, `PruebasServicios.cs:92,162` | — |
| 10 | Se gasta primero lo gratis y el precio se ve antes de cobrar | Cumple | `PantNivel.cs`, `Servicios/Progreso.cs:381` | La confirmación sale una vez por sesión |
| 6 | La pista marca el próximo giro y avisa si no alcanza, sin cobrar | Cumple | `Nucleo/Intento.cs`, `Pantallas/PantNivel.cs:125`, `Juego/Tablero.cs:59,256`, `LaMismaPistaNoSeCobraDosVeces` | [2] corregido |
| 6 | Deshacer devuelve la orientación y el giro | Cumple | `PantNivel.cs`, `Nucleo/Intento.cs:150` | [11] (sonido) |
| 6, 10 | +3 giros, una sola vez por intento | Cumple | `PantNivel.cs`, `Servicios/Partida.cs:72` | Texto acortado [22] |
| 6, 10 | Reiniciar, gratis y sin límite | Cumple | `PantNivel.cs`, `Ventanas.cs` | [18] |
| 10 | Sin saldo: se conserva el intento y se ofrece reiniciar | Cumple | `PantNivel.cs` | — |
| 6 | Sin giros: reiniciar, deshacer o +3 | Cumple | `Ventanas.cs`, `PantNivel.cs` | [22] |
| 5 | Pausa: continuar, reiniciar, ajustes y mapa | Cumple | `Ventanas.cs` | — |
| 5 | Pausa sola al recibir una llamada o cambiar de app | Cumple | `PantNivel.cs` | Probar en teléfono |
| 5, 20 | Guardar tras cada toque y reconstruir al volver | Cumple | `Servicios/Partida.cs:21-45`, `PruebasServicios.cs:482,615` | Falta verlo cerrando la app en un teléfono |

### Llegada y video

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 6 | Al ganar se desactivan los controles y se guarda antes de animar | Cumple | `PantNivel.cs`, `Servicios/Partida.cs:31-38` | — |
| 6 | El recorrido se puede saltar | Cumple | `PantNivel.cs` | [22] |
| 4 | Hora, +140 y «Siguiente» en primer plano | Cumple | `HojaLlegada.cs` | — |
| 6 | Mejor marca e insignia por giros mínimos | Cumple | `HojaLlegada.cs`, `Servicios/Progreso.cs:187-189` | — |
| 16 | Al llegar se encienden los faroles | Cumple | `PantNivel.cs`, `Juego/Ambiente.cs` | — |
| 6 | Recuperar la llegada si se cerró la app | Cumple | `Pantallas/PantInicio.cs:78`, `PruebasServicios.cs:244` | El final de N130 también se vuelve a ver [15] |
| 4, 13 | Duplicar con video solo si está disponible, y en segundo plano | Cumple | `Pantallas/HojaLlegada.cs:17,32` (`Video.Ofrecer`), `Servicios/Anuncios.cs:45` | **Simulado.** Sin probar con un anuncio real |
| 13 | Saldo, progreso y clave del premio en la misma operación; repetir no paga | Cumple | `Servicios/Progreso.cs:256-313`, `PruebasServicios.cs:179,482` | — |
| 13 | Las 140 se guardan antes del video; cerrarlo no premia | Cumple | `Servicios/Anuncios.cs:47-63`, `PruebasServicios.cs:305` | — |
| 13 | El premio tardío se abona una vez, aunque se esté en otro nivel | Cumple | `Juego/Arranque.cs`, `PruebasServicios.cs:261,286` | Si la hoja sigue abierta, también avisa [8] |
| 8 | Anunciar que se abrieron el capítulo siguiente y el desvío X | Cumple | `HojaLlegada.cs`, `Servicios/Progreso.cs` | Visto en el código, no en pantalla |
| 12 | Anunciar el bus Brisa en N013 | Cumple | `Pantallas/HojaLlegada.cs:31,44-45` | [7] corregido: «Siguiente» enseña primero el premio |

### Mapa, rutas extra y postales

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 8 | Diez capítulos de 13 niveles con su progreso | Cumple | `MapaMundo.cs` | — |
| 5 | Repetir cualquier nivel superado, con su marca y su mínimo | Cumple | `PantMapa.cs` | — |
| 8 | El último nivel abre a la vez el capítulo y su desvío X | Cumple | `Servicios/Progreso.cs:192-211,285-286`, `PruebasServicios.cs:220` | — |
| 5 | Conservar el nivel elegido y la posición del mapa | Cumple | `Pantallas/PantMapa.cs:28,46`, `ElMapaSeAbreDondeEstaba` | — |
| 5 | Recorrer el mapa con el dedo | Cumple | `Pantallas/PantMapa.cs:13-17` | [4] corregido |
| 8 | Cada ruta X da una postal, sin monedas | Cumple | `PruebasServicios.cs:202`, `Ventanas.cs` | — |
| 8 | Las imágenes de las 10 postales y la final | Cumple | `Art/Laminas/Postal_X01`…`Postal_X10` y `Postal_Final`; fuente `ArtSource/Blender/scripts/r13_postales.py` | Vistas en el álbum del juego. Hoja de contacto: `ArtSource/Renders/muestra_postales.jpg` |

### Radio y final

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 9 | Mensajes por capítulo, en orden, omitibles y repetibles | Cumple | `PantRadio.cs`, `PruebasServicios.cs:850` | — |
| 9 | Guion de la radio | Cumple | `Resources/Datos/radio.json`, `textos.json` | 33 líneas son propuesta por aprobar (`Docs/Decisiones.md`) |
| 9 | Cada capítulo con su propia señal sonora | Cumple | `Pantallas/Suena.cs:29`, `Sonido/SonidoRuta.cs:131`, `Sonido/SenalDeRadio.cs`, `CadaCapituloTieneSuSenal` | Enlazadas. Nadie las ha escuchado todavía |
| 16 | La frase empieza cuando termina el chasquido | Cumple | `Sonido/SonidoRuta.cs:131-156` | — |
| 16, LEEME | Texto siempre visible aunque la voz esté apagada | Cumple | `PantLlamada.cs` | — |
| 17 | Voz en español colombiano | Pendiente externo | `Sonido/SonidoRuta.cs:176` | Toma de prueba autorizada; hoy no hay voces grabadas |
| 9 | Último plano de N130: motor apagado, medio segundo, saludo, resolver y postal con café | Cumple | `Pantallas/PantNivel.cs:157-158`, `Pantallas/PantFinal.cs:18-23`, `Postal_Final` | El aire antes de la puerta dura 1,1 s (0,5 + 0,6), no medio segundo |

### Garaje, tienda y compras

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 3, 12 | Girar el bus con el dedo antes de elegirlo | Cumple | `PantGaraje.cs` | — |
| 12 | Siete vehículos con su forma de obtenerlos | Cumple | `Pantallas/PantGaraje.cs`, `economia.json`, `Art/Modelos/Bus_*.fbx` (los siete) | Los siete vistos en garaje, tienda, inicio y tablero dentro de Unity |
| 12 | «Probar» muestra el bus en una curva y vuelve al mismo punto del garaje | Cumple | `Pantallas/PantGaraje.cs:53` (`D` guarda bus, origen y giro) | [17] corregido |
| 12 | Tienda con vehículos, monedas y dúo; el dúo se oculta si ya se tiene uno | Cumple | `PantTienda.cs`, `PruebasServicios.cs:450` | — |
| 13 | Precio de la tienda del teléfono; sin conexión no se enseña | Cumple | `PantTienda.cs`, `Servicios/Tienda.cs:94,118` | [22] (tamaño del aviso) |
| 13 | Pago pendiente: decir «Procesando» y esperar | Cumple | `Servicios/Tienda.cs`, `Pantallas/PantTienda.cs`, `Juego/Arranque.cs:58`, `LoQueEstaEnTramiteNoSeVuelveACobrar`, `LasComprasTardiasSiempreAvisan` | **Simulado.** [3] y [6] corregidos |
| 12 | Equipar solo cambia el aspecto | Cumple | `Servicios/Progreso.cs:464`, `Juego/BusVista.cs` | — |
| 13, 20 | No entregar dos veces; confirmar solo tras guardar | Cumple | `PruebasServicios.cs:327,367` | — |
| 13 | Restaurar devuelve vehículos y no monedas | Cumple | `PantTienda.cs`, `PruebasServicios.cs:399` | [29] |
| 13 | Reembolso sin saldo negativo | Cumple | `PruebasServicios.cs:427`, `Juego/Arranque.cs:58` | **Simulado.** El aviso tardío ya sale en pantalla [6] |
| 16 | La tienda solo celebra al recibir; pendiente sin campana | Cumple | `PantGaraje.cs` | — |
| 13, 20 | Probar cancelación, duplicado, sin red, pendiente, recuperación y reembolso en las tiendas | Pendiente externo | — | Entornos de prueba de Apple y Google, grabando cada resultado |

### Cuenta, ajustes y privacidad

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 5 | Al vincular, comparar fecha, nivel y saldo y dejar elegir | Cumple | `VentAjustes.cs`, `VincularNoSumaNiDuplicaElKit`, `ElNivelAbiertoNoEscribeEnOtroPerfil` | [5] corregido |
| 5, 13 | Reconciliar al volver la conexión antes de sustituir nada | Cumple | `Servicios/Cuenta.cs`, `Juego/Arranque.cs:58,68,70,72`, `DosTelefonosConLaMismaCuentaNoSePisan` | **Simulado.** [1] corregido; la ventana se vio en pantalla (`Docs/Fallos.md`, 7) |
| 5 | Avisar al invitado de que su avance vive solo en ese teléfono | Cumple | `VentAjustes.cs` | — |
| 5 | Sonido, movimiento reducido, idioma, restaurar, cerrar sesión y eliminar cuenta | Cumple | `VentAjustes.cs` | — |
| 5 | Subtítulos | Cumple | `Pantallas/VentAjustes.cs:16`, `Pantallas/Puentes.cs:38` (`HayVoz`) | Siempre puestos y fijos mientras no haya voz grabada; al tocarlo lo explica |
| 5 | Soporte y política de privacidad | Pendiente externo | `VentAjustes.cs` | Los enlaces: hoy dicen «Estará listo antes de publicar» |
| 5 | Eliminar cuenta y datos, con confirmación | Cumple | `VentAjustes.cs`, `Servicios/Cuenta.cs:142` | Borrado en el servidor: con el proveedor real |
| Encargo | Datos que salen del teléfono | Cumple | `Packages/manifest.json`, `ProjectSettings/UnityConnectSettings.asset`, APK de prueba | Nada del juego envía datos. Estadística de hardware de Unity apagada (`submitAnalytics: 0`) y paquete de compras fuera: el APK ya no pide el permiso de cobro. Al añadir anuncios y cuenta: formularios de privacidad y permiso de seguimiento |

### Accesibilidad

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| LEEME | Todo se entiende sin sonido | Cumple | Avisos, línea verde, marcas de parada, texto de radio | Confirmarlo con una partida en silencio (pág. 20) |
| Encargo | Botones de 44 pt | Parcial | `UI/Kit.cs` (`Boton.Minimo`), `Juego/Arranque.cs` (`Escalar`) | El mínimo sale de los puntos de cada teléfono: 44 pt también en 360 y en 320. Las barras de volumen miden 44 pt o más desde 360 pt de ancho y 39,1 en 320×568. Calculado, sin probar en un teléfono de ese tamaño |
| 5 | Movimiento reducido | Cumple | `UI/EfectosUI.cs`, `Juego/Tablero.cs:325`, `Juego/Ambiente.cs:112,167`, `Pantallas/HojaLlegada.cs:51`, `Navegador.cs:58`, `Ventanas.cs:89`, `MapaMundo.cs:111`, `PantInicio.cs`, `PantLlamada.cs:80`, `PantGaraje.cs:40,134` | Siguen, suaves, el agua de la cascada, el vaivén de las matas y el titilar de los faroles (van en los sombreadores) |
| Encargo | Contraste | Cumple | `Juego/Paleta.cs` | Texto normal entre 6,9 y 13,7 a 1. Blanco sobre cereza o menta honda: 4,0–4,4, válido solo con letra grande. Botón apagado: 3,6 |
| 5 | Textos en español, inglés y portugués | Cumple | `Resources/Datos/textos.json` (384 claves, completas); capturas en portugués a 9:16 y 19,5:9 | Los de [22] quedan en 10 pt o más a 375 pt de ancho. Falta que los lea alguien nativo |

**Zonas de toque.** 1 pt = 2,88 unidades del lienzo en un teléfono de 375 pt de ancho; 44 pt = 127 u. `Boton` completa la zona hasta 127×127 u sin cambiar el dibujo, así que Saltar, Omitir, la X, Pausa, Atrás, las pestañas, los idiomas y las líneas de Ajustes llegan todos a 44,1 pt, sin pisarse: las líneas están a 130 u una de otra.

| Queda | Unidades | 375 pt | 360 pt | 320 pt |
|---|---|---|---|---|
| Barras de volumen (`VentAjustes.Barra`) | 120 de alto | 41,7 | 40,0 | 35,6 |
| Interruptores | 180×126 | 62,5×43,8 | 60×42 | 53×37 |
| Cualquier botón pequeño | 127 | 44,1 | 42,3 | 37,6 |
| Ayudas | 138 de alto | 47,9 | 46,0 | 40,9 |

Arreglo de una vez: que `Boton.Minimo` salga del ancho real del teléfono en puntos, y subir `Barra` a 127 u.

### Sonido

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 17 | Cuatro capas sincronizadas con `PlayScheduled` y margen de 0,2 s | Cumple | `Sonido/SonidoRuta.cs:17,385,392` | — |
| 17 | Niveles por estado según la tabla | Cumple | `Sonido/Mezcla.cs:67-76`, `LaTablaDeLaPagina17` | — |
| 17 | Fundidos mediante estados del AudioMixer | Parcial | `Sonido/Mezcla.cs` | A propósito y anotado en `Docs/Decisiones.md`: se hacen por código, con los mismos tiempos. Falta el sí del dueño |
| 17 | Con dos giros y un error, tensión durante ocho compases como mucho | Cumple | `Sonido/Mezcla.cs:56,94,197`, `PruebasSonido.cs:78` | [11] corregido |
| 14 | Si se piensa mucho, sin percusión ocho compases | Cumple | `Sonido/Mezcla.cs:56,211`, `PruebasSonido.cs:108` | — |
| 16 | Conexión separada 250 ms; tope una vez por segundo | Cumple | `Sonido/Mezcla.cs:275-282`, `PruebasSonido.cs:250` | — |
| 16 | Motor hasta +6 % y apagado en el garaje | Cumple | `Sonido/Mezcla.cs:297`, `PruebasSonido.cs:264` | — |
| 16 | Giro tenue al cambiar de bus en el garaje | Cumple | `Pantallas/Suena.cs:17` (`Vehiculo`) | A media fuerza |
| 16 | La lluvia se va al abrir el tablero y vuelve en los capítulos de lluvia | Cumple | `Suena.cs`, `Juego/Ambiente.cs` | — |
| 14 | La melodía completa solo en terminal, radio y regreso | Cumple | `Sonido/Mezcla.cs:67-76` | [14] corregido |
| 17 | La voz baja la música en 120 ms y la devuelve en 450 | Cumple | `Sonido/Mezcla.cs:174-184`, `PruebasSonido.cs:129` | Solo con voz grabada: las frases escritas ya no bajan la música |
| 17 | Música, efectos, ambiente y voz separados y guardados | Cumple | `VentAjustes.cs`, `PruebasServicios.cs:783` | — |
| 17 | Techo de −1 dBTP | Cumple | `Sonido/TechoDeSalida.cs`, `LaMezclaNuncaPasaDelTecho` (`PruebasSonido.cs:483`) | −1,4 dBTP en una partida **simulada** con los WAV reales. Volumen por tramo en `Docs/Decisiones.md`; falta volver a grabar una partida |
| 17, 20 | Recuperarse de audífonos, llamadas y anuncios | Parcial | `Sonido/SonidoRuta.cs:101,283` | El código está; falta comprobarlo en un teléfono |
| 15, 17 | Escuchar en audífonos, altavoz mono, diez repeticiones y en silencio | Pendiente externo | — | Una persona y un teléfono |

### Arte, rendimiento y plataforma

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 18 | El bus sigue la curva y sus ruedas giran con el avance | Cumple | `Juego/BusVista.cs` | — |
| 18 | Cámara ortográfica en el tablero | Cumple | `Juego/CamaraOblicua.cs` | — |
| 18 | La misma terminal en Inicio, Garaje y llegada | Cumple | `Juego/Ambiente.cs`, `Pantallas/PantGaraje.cs:27` (`Garaje_Fondo`), `Art/Laminas/Inicio_Terminal` | Visto en capturas |
| 18 | Vertical 9:16 con áreas seguras | Cumple | `UI/Kit.cs`, `Juego/Arranque.cs` | [27] |
| 18 | Probar a 320, 360 y 430 pt de ancho | Cumple | `Docs/Pantallas/corto_*.jpg` (9:16, la proporción de 320×568 y 360×640) y `alto_*.jpg` (19,5:9) | Hecho en el editor, sin cortes. No en teléfonos |
| 18 | Modelos modulares: .blend, FBX, texturas, prefab y captura | Parcial | `Art/Modelos` (43 FBX), `ArtSource/Blender`, `ArtSource/Renders` | A propósito y anotado en `Docs/Decisiones.md`: sin prefabs, se montan por código (`CatalogoArte`). Falta el sí del dueño |
| 18 | Láminas de radio y garaje; iconos | Cumple | `Art/Laminas`, `Art/Iconos` | — |
| 18 | Licencias de lo usado | Cumple | `Fonts/OFL.txt` | — |
| 2, 20 | Rendimiento | Pendiente externo | 60 cuadros fijados en `Juego/Arranque.cs:31`; llamadas de dibujo en `Docs/Fallos.md`, 24 | Medir en un teléfono modesto: fluidez, memoria, calor y el tirón al crear un capítulo del mapa (`Pantallas/MapaMundo.cs`) |
| 18 | Icono de la app | Cumple | `Art/Marca/Icono_App_1024.png`, `Editor/Compilar.cs` | — |

### Pruebas y entrega

| Pág. | Requisito | Estado | Dónde | Qué falta |
|---|---|---|---|---|
| 20 | Los 140 niveles resueltos en C#, con bordes, cruces y paradas | Cumple | `Tests/EditMode` (86 pruebas), `Data/pruebas/probar_nucleo.sh` | 84 pasaron también dentro de Unity (`Docs/Pruebas_Unity_2026-12-19.json`); las dos nuevas de sonido, solo fuera |
| 11 | 12 perfiles × 130 niveles contra `saldos.csv` | Cumple | `PruebasServicios.cs:106` | — |
| 21 | Los 140 en Unity contra el atlas | Cumple | `Pantallas/Robot.cs` | Coinciden giros y límites. El CSV no anota paradas ni trayectoria: las comparan las pruebas de `PruebasNucleo.cs:88` |
| 20 | Toques rápidos, salir a mitad de giro, cerrar al llegar, pausar el motor | Cumple | `Pantallas/Robot.cs:114` (`Maltratar`), `PruebasServicios.cs:482,615` | En el **editor**, 19 comprobaciones bien en N033 (leí la salida del robot) y en N006 (según `Docs/Entrega.md`). El cierre forzado en la llegada se probó en Android 16 simulado (`Docs/Fallos.md`, 23) |
| 20 | Cada prueba con nivel, versión, dispositivo, acciones, esperado y obtenido | Cumple | `Docs/Pruebas.md`, `Docs/Fallos.md`, `Docs/Entrega.md`, `Docs/Niveles.csv` | El registro lleva versión, equipo, acciones, esperado y obtenido, y la salida de las 19 comprobaciones |
| 21 | Observar a cinco personas nuevas | Pendiente externo | — | Cuatro de cinco deben resolver N001 sin ayuda |
| 21 | Registro de compras duplicadas o tardías | Parcial | `PruebasServicios.cs:261-440` | Hecho con la tienda **simulada**; falta el de las tiendas reales |
| 21, LEEME | Compilación de prueba | Cumple | `~/UnityBuilds/ruta13.apk` (arm64, Android 8 a 16, 16 KB comprobado) y `~/UnityBuilds/dd-ruta13` (iPhone simulado) | Son anteriores al volumen nuevo, al bus Niebla y a las últimas postales: hay que repetirlas antes de entregar |
| 21, LEEME | Informe por dispositivo | Pendiente externo | `Docs/Entrega.md` (solo simulados) | iPhone y Android reales |
| 21, LEEME | Video desde el acceso hasta la primera llegada | Cumple | `Docs/Ruta_13_Recorrido.mp4` | 33 s grabados en el iPhone 18 Pro simulado, con toques reales y el sonido del juego |
| LEEME | Registro de decisiones | Cumple | `Docs/Decisiones.md` | — |
| 21 | Proyecto fuente entregable | Parcial | Repositorio de git sin ningún commit | El primer commit |

## Qué queda sin comprobar

- **Teléfonos reales**: fluidez, batería, calor, vibración, audífonos, altavoz mono e interrupciones por llamada.
- **Tiendas, anuncios y cuentas reales**: todo lo probado es simulado.
- **El sonido**: nadie lo ha escuchado, ni en el Mac ni en un teléfono. Las cifras por tramo salen de una partida simulada con los archivos de verdad; falta volver a grabar una partida con la mezcla nueva.
- **Las compilaciones de prueba** no llevan todavía el volumen nuevo, el bus Niebla ni las últimas postales.
- **Los tamaños de texto y de celda** son cálculos con las medidas del código y de la fuente, apoyados en capturas del editor a 9:16 y 19,5:9.
