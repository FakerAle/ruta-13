# Laminas de Ruta 13

Todas miden 1290 x 2796 px, menos las postales. Los puntos van de 0 a 1 desde la esquina de abajo a la izquierda.
Salen de `ArtSource/Blender/scripts/r13_laminas.py` (proyectados con la camara de cada lamina); `-- md` vuelve a escribir este archivo.

## Inicio

Orden de atras hacia adelante: `Inicio_Cielo` (opaca), `Inicio_Montanas`, `Inicio_Terminal` (incluye la plaza mojada), `Inicio_Bus_<Modelo>` (bus + su reflejo + la luz de los faros en el piso), `Inicio_Frente` (cafeto).
Camara: posicion (0, -3.47, .42), campo vertical 46 grados, horizonte en y = .50.
La terminal y el bus comparten piso: si hay paralaje, deben moverse juntas. El cielo y las montanas pueden moverse aparte.

| punto | x · y |
|---|---|
| faro del bus derecho | (0.5617 · 0.3916) |
| faro del bus izquierdo | (0.3671 · 0.3961) |
| farol 1 | (-0.2017 · 0.5649) |
| farol 2 | (0.2974 · 0.5544) |
| puerta terminal | (0.0164 · 0.4760) |
| ventana 1 | (-0.3680 · 0.5000) |
| ventana 2 | (0.3194 · 0.5000) |
| letrero 13 | (0.4786 · 0.5410) |
| baliza del viaducto | (0.8649 · 0.6992) |

El farol 1 y la ventana 1 caen fuera de la pantalla (x negativa): no llevan halo.

### Buses

Todos usan la misma camara, el mismo sitio y los mismos dos puntos de faro que `Inicio_Bus_Ruta13`: derecho (0.5617 · 0.3916), izquierdo (0.3671 · 0.3961).
Laminas listas: `Inicio_Bus_Ruta13`, `Inicio_Bus_Brisa`, `Inicio_Bus_Chiva`, `Inicio_Bus_Orbita`, `Inicio_Bus_Mirador`, `Inicio_Bus_Lucero`, `Inicio_Bus_Niebla`, `Inicio_Bus_Carnaval`, `Inicio_Bus_Espanto`.
En `Inicio_Bus_Orbita` los faros son cunas alargadas, no discos: el mismo punto cae en su centro, pero el halo conviene un 30 % mas chico.

## Radio

Orden: `Radio_Fondo` (opaca, lo que se ve por la ventana), `Radio_Ventana` (marco), `Radio_Mesa` (mesa, radio, pocillo y microfono).
Camara del fondo: posicion (-.035, -5.95, .46), campo vertical 46 grados, horizonte en y = .655.

| punto | x · y |
|---|---|
| baliza del viaducto | (0.8295 · 0.8304) |
| faro del bus derecho | (0.5493 · 0.5899) |
| faro del bus izquierdo | (0.4471 · 0.5913) |
| farol 1 | (0.0834 · 0.6875) |
| farol 2 | (0.3798 · 0.6840) |
| pantalla de la hora (centro) | (0.6946 · 0.4618) |
| pantalla de la hora (tamano util) | (0.2128 · 0.0303) |
| led | (0.8941 · 0.4613) |
| perilla izquierda | (0.6537 · 0.3931) |
| perilla derecha | (0.8508 · 0.3931) |
| altavoz (centro) | (0.4316 · 0.4250) |
| microfono | (0.1819 · 0.3788) |
| canto de la mesa | (0.5000 · 0.3060) |

La hora se escribe dentro de la pantalla oscura (centro y tamano util de la tabla). El led y las perillas ya vienen dibujados; el led puede llevar halo.

## Garaje

`Garaje_Fondo` es opaca y esta hecha con la camara exacta de PantGaraje: campo vertical 24 grados, distancia 6.934, altura 1.687, mirando a la altura .02.
La tarima tiene radio .640 y su cara de arriba esta en altura 0, donde apoyan las ruedas de los buses `_Alta`.

| punto | x · y |
|---|---|
| tarima (centro, altura 0) | (0.5000 · 0.4936) |
| tarima borde izquierdo | (0.0427 · 0.4936) |
| tarima borde derecho | (0.9573 · 0.4936) |
| tarima borde de adelante | (0.5000 · 0.4390) |
| tarima borde de atras | (0.5000 · 0.5395) |
| lampara 1 | (0.1097 · 0.8380) |
| lampara 2 | (0.8903 · 0.8380) |

## Terror, la curva 32

Orden: `Terror_Fondo` (opaca) y `Terror_Frente` (con alfa). Salen de `r13_postales2.py`. Puntos medidos sobre la imagen, para parpadeos y halos; las luces ya vienen dibujadas.

| punto | x · y |
|---|---|
| faro del bus viejo izquierdo | (0.409 · 0.433) |
| faro del bus viejo derecho | (0.465 · 0.435) |
| ventana de la casona | (0.599 · 0.729) |
| farol de la izquierda | (0.108 · 0.574) |
| farol del poste | (0.726 · 0.682) |
| farol del borde derecho | (0.997 · 0.425) |
| farolito izquierdo de la casona | (0.459 · 0.682) |
| farolito derecho de la casona | (0.623 · 0.682) |
| luna (centro; radio .108 del ancho) | (0.700 · 0.872) |
| rombo 32 | (0.646 · 0.415) |

## Ruta 3013

Orden: `Futuro_Fondo` (opaca) y `Futuro_Frente` (con alfa). Salen de `r13_futuro_laminas.py`. Puntos medidos sobre la imagen; las luces ya vienen dibujadas.

| punto | x · y |
|---|---|
| hoyo negro (centro; radio .108 del ancho) | (0.600 · 0.812) |
| letrero TERMINAL 13 | (0.518 · 0.684) |
| puerta de la terminal | (0.511 · 0.556) |
| valla 3013 | (0.800 · 0.288) |
| faro del bus izquierdo | (0.178 · 0.351) |
| faro del bus derecho | (0.296 · 0.348) |

El rio de estrellas sube de (0.10 · 0.36) al hoyo: si lleva particulas, que suban por ahi.

## Postales

Las `Postal_*` miden 1440 x 1052 px y son opacas. `Postal_Futuro` y `Postal_Vuelta` salen de `r13_futuro_laminas.py`. `Postal_Mar`, `Postal_Saca`, `Postal_Nueva` y `Postal_T` salen de `r13_postales3.py`.

## Halos del tablero

En `BusVista` los destellos de los faros estan en (+-.075, .10, .335). Los faros de los buses de tablero, con la escala .88, quedan en (+-.104, .156, .435) para la flota nueva y en (+-.130, .199, .368) para `Bus_Ruta13`.

## Flota 3

`Inicio_Bus_Manigua`, `Inicio_Bus_Trasnocho`, `Inicio_Bus_Greca`, `Inicio_Bus_Rugido`, `Inicio_Bus_Batiscafo`, `Inicio_Bus_Paletero`, `Inicio_Bus_Tuerca` salen de `r13_laminas3.py`, con la misma camara, el mismo sitio y los mismos dos puntos de faro que los demas: derecho (0.5617 · 0.3916), izquierdo (0.3671 · 0.3961).
En `Inicio_Bus_Trasnocho` los faros son los dos ojos del zombi y quedan un poco mas abajo: derecho (0.545 · 0.385), el que salta en su resorte, e izquierdo (0.366 · 0.385), a medio parpado. El halo conviene un 30 % mas chico.

## Elementos (1.1.0)

`Inicio_Bus_Candela`, `Inicio_Bus_Aguacero` e `Inicio_Bus_Centella` salen de `r13_laminas4.py`, con la misma camara, el mismo sitio y los mismos dos puntos de faro que los demas: derecho (0.5617 · 0.3916), izquierdo (0.3671 · 0.3961).
Lo vivo lo pone `Scripts/Juego/EfectosBus.cs` encima de la lamina (`EfectosBus.EnInicio`), con estos puntos:

| bus | punto | x · y |
|---|---|---|
| Candela | chimenea derecha | (0.822 · 0.578) |
| Candela | chimenea izquierda | (0.691 · 0.576) |
| Candela | llamita (cara) | (0.6455 · 0.562) |
| Candela | copete de la llamita | (0.663 · 0.6485) |
| Aguacero | pez | (0.632 · 0.580) |
| Aguacero | boca de la pecera | (0.634 · 0.615) |
| Aguacero | base de la pecera | (0.634 · 0.542) |
| Aguacero | cresta de la ola: punta de la derecha, centro, punta de la izquierda | (0.8695 · 0.566), (0.734 · 0.581), (0.635 · 0.563) |
| Centella | bobina de atras | (0.772 · 0.598) |
| Centella | bobinas de los lados | (0.795 · 0.581), (0.641 · 0.579) |
| Centella | nube | (0.631 · 0.5745) |
| Centella | aletas | (0.967 · 0.560), (0.702 · 0.557) |
| todos | rueda delantera, rueda trasera | (0.686 · 0.332), (0.873 · 0.357) |

En el tablero y el Garaje los mismos sitios van en medidas del modelo (x, alto, largo) dentro de `EfectosBus.cs`: chimeneas (+-.094, .642, -.275), copete (.012, .818, -.014), pez (0, .628, .096), cresta (0, .649, -.203) y (+-.167, .605, -.255), bobinas (0, .705, -.33) y (+-.108, .642, -.15), nube (0, .613, .1).
