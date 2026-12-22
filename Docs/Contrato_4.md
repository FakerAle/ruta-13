# Ruta 13 · 1.1.0 (22 dic 2026) — reparto y contrato

Sigue valiendo lo de `Contrato.md`, `Contrato_2.md` y `Contrato_3.md` (estilo, **sin sombras**, nada de commits, Blender en segundo plano)
salvo lo que aquí cambie. La 1.0.0 ya está publicada en la App Store y en la prueba cerrada de Google Play.

## Qué pidió el dueño (resumen fiel)
1. Entrar **directo** con Google y con Apple, sin la página de Unity.
2. **Energía**: 30 de tope, cada partida (y cada repetición) gasta 5, ganar un nivel devuelve 5, un video da 15 (3 al día), se recarga con el tiempo.
3. A los 10 minutos de juego, invitar a calificar y regalar 1.000 monedas, una sola vez.
4. **Paquete de mejoras x15**: en cada nivel 2 pistas y 2 repeticiones gratis, 1 giro más, energía hasta 50 y una buena cantidad de monedas.
5. **Paquete de anuncios** (4.900 COP): los premios de los videos llegan sin verlos, y 1 giro más por nivel. Con videos se consigue oro, energía y,
   por cierta cantidad, un bus gratis. Los paquetes x15 llevan un **color especial**.
6. «+ giros» = 1 giro por 100 monedas, las veces que se quiera.
7. **Tienda**: primero ofertas y niveles gratis, después vehículos y monedas. Muchas más monedas por compra (4.900 COP → 5.000 o más).
8. **Mapa y árboles**: «que sea un poquito más colorido el juego y todo, mejoras leves en todo el mapa y en todos los árboles… a nivel gráfico, que sea mucho mejor».
9. **Paquete de 3 buses por plata con efectos especiales**: «que uno tenga fuego, un bus de agua, yo qué sé».
10. En los buses, que se entienda si se compran con **monedas del juego** o con **dinero de verdad**.
11. Pruebas de todo: niveles pasables con los giros contados, energía, paquetes. ClaudeX a la mitad de los mapas.

## Reparto
| Zona | Dueño |
|---|---|
| Tres buses nuevos y sus efectos, color del mundo y de los árboles, iconos nuevos | **Arte** (agente) |
| Todo lo demás: servicios, pantallas, cuenta, anuncios, compras, textos, niveles, pruebas, compilación, tiendas | Principal |

**Archivos de Arte** (nadie más los toca hasta la entrega): `ArtSource/**`, `Assets/Ruta13/Art/**`, `Assets/Ruta13/Shaders/**`,
`Scripts/Juego/{BusVista,Paisaje,Ambiente,Formas,CatalogoArte,Paleta}.cs`, `Scripts/Pantallas/MapaMundo.cs` y archivos nuevos en `Scripts/Juego`.
Si necesita un cambio en otro archivo (por ejemplo `PantGaraje.cs`), lo **pide por escrito** en su entrega con la línea exacta.

## Dónde trabaja Arte
En una **copia** del proyecto: `~/UnityBuilds/ruta13-arte` (con su `Library`). El editor abierto de `~/Documents/Ruta13` es del principal: no se usa ni se toca.
Al entregar, el principal copia de vuelta los archivos de Arte. La Mac tiene 16 GB y el intercambio casi lleno: **una sola cosa pesada a la vez** (Blender o Unity, no las dos), Unity en
lote (`-batchmode`) o abierto solo el rato que haga falta, y cerrar siempre lo que uno abrió (por su PID, nunca por nombre: hay otros Unity que no son nuestros).

## Buses nuevos (nombre = igual en todos los idiomas)
| Modelo | Nombre | Qué es | Efecto especial |
|---|---|---|---|
| `Bus_Candela` | Candela | bus de **fuego**: carrocería de brasa y cobre, rejilla de fragua, llamas en los guardabarros | llamas vivas en el techo y las ruedas, chispas, estela de fuego en la carretera |
| `Bus_Aguacero` | Aguacero | bus de **agua**: vidrio y agua, olas por los lados, un pececito adentro | agua que corre por la carrocería, gotas, estela de olas y espuma |
| `Bus_Centella` | Centella | bus de **rayo**: metal azul noche con nubes de tormenta y bobinas | rayos que saltan entre las bobinas, destellos, estela eléctrica |

Cada uno entrega lo mismo que los de la 0.3.0: `Bus_X.fbx`, `Bus_X_Alta.fbx`, textura, `Art/Iconos/Bus_X.png`, `Art/Laminas/Inicio_Bus_X.png`, medidas en `ArtSource/Renders/laminas.md`
y hoja de muestra. Mismos ejes, huella, ruedas (`Rueda_*`) y faros. Los efectos se ven **en tres sitios**: en el tablero (`BusVista`), en el Garaje y en el Inicio (allí el bus es una lámina 2D:
un efecto de interfaz encima, o lo que mejor quede). Todo lo que se busque con `Shader.Find` se llama `Ruta13/*`.

## Mundo más colorido
- Leve pero que se note de un vistazo: hojas con más variedad de verdes y toques de color (guayacán amarillo, ocobo rosado, heliconias, flores), copas con más forma y luz, suelo con más vida,
  carretera y losas igual de legibles que hoy. Cada paisaje (cafetal, tierra caliente, costa, páramo, desierto) con su propio acento. La curva 32 sigue siendo fría y da miedo; Ruta 3013 sigue en sus turquesas.
- También el **mapa de niveles** (`MapaMundo`).
- Lo que al dueño ya le encanta no cambia de idea: inicio, mapa, logo, radio y buses siguen siendo los mismos, solo más bonitos.
- **Legibilidad primero**: nada puede confundirse con carretera, ni taparla, ni con las losas móviles (marco dorado), unidas (menta) o la pista (blanca).

## Iconos nuevos (3D, como los demás; 512 px)
`Energia` (un rayo dorado), `Video` (claqueta o pantalla con «play»), `VideoLibre` (lo mismo con corona o visto bueno), `Regalo` (caja con moño y monedas), `Mejoras` (el morral repleto: linterna, monedas,
rayo y flecha de giro; es la foto del paquete x15), `Elementos` (los tres buses nuevos juntos, 1024×640, foto de su paquete).

## Peso
La app de Android descarga 187 MB. **El arte nuevo no puede sumar más de 10 MB** y, si algo se puede aligerar sin que se note (compresión de mallas `_Alta`, tamaños), mejor.
