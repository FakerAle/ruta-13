# Ruta 13 · Tercera entrega, 0.3.0 (20 dic 2026) — reparto y contrato

Sigue valiendo todo lo de `Docs/Contrato.md` y `Docs/Contrato_2.md` (estilo, **sin sombras**, nada de internet, nada de Meshy, nada de commits,
Blender siempre en segundo plano y uno por agente, el editor de Unity lo maneja **solo el principal**) salvo lo que aquí cambie.

## Qué pidió el dueño (resumen fiel)
1. Ranking solo con cuenta vinculada y nombre puesto. Primer cambio de nombre gratis; desde el segundo, 1.000 monedas. Fuera los perfiles de ejemplo: queda uno, **ClaudeX**.
2. «Hasta el mar» (N131–N300) **gratis**. Lo demás sigue a 4.900.
3. **Buses nuevos** «que no sean tanto bus, sino otro tipo de modelos también, muy llamativos»: uno de animales con logos de animales y **un miquito asomado
   por la ventana**, uno de zombis, «cositas así». *«Manteniendo la estética de los buses como los has creado, que son demasiado lindos: el de carnaval,
   el de fantasma, el de la nave»*. Se compran con monedas, a varios precios.
4. **50 curvas más** (T101–T150, gratis) y **una historia futurista de 100 niveles**, gratis: el bus cae en un **hoyo negro**, queda atrapado en un mundo todo
   futurista y tiene que **recoger información y conseguir los materiales** para volver al pasado.
5. Las historias nuevas también van en la radio. Todo lo demás se queda como está: le encanta.

## Nombres
- El mundo nuevo se llama **«Ruta 3013»**. Interno: `Viaje.Futuro`, niveles `F001`–`F100`, 10 capítulos de 10. Clave de arte: sufijo `_F`.
- Es el **mismo Eje Cafetero mil años después**: palmas de cera de luz, cafetales en cúpulas de vidrio, casas de bahareque que flotan, terminal 13 con
  hologramas, jeeps que vuelan. Nada de ciudad gris genérica: hermoso, limpio, con neblina violeta y luz turquesa y magenta, y a ratos algo familiar que duele
  (un balcón de colores, una ruana en una vitrina). Se tiene que distinguir de un vistazo de la historia (cálida, verde) y de La curva 32 (fría, seca).
- Pieza nueva del tablero: **hoyo negro**. Van en parejas del mismo color: el bus entra por uno y sale por el otro.
- En cada parada se recoge una **pieza** (una cápsula que brilla); cada nivel deja un **registro** para leer en la radio, y cada capítulo, una parte de la máquina para volver.

## Vehículos nuevos (nombre = igual en todos los idiomas)
| Modelo | Nombre | Qué es | Cómo se consigue |
|---|---|---|---|
| `Bus_Manigua` | Manigua | bus de la selva: huellas, loguitos de animales pintados, orejas de jaguar, **miquito asomado por la ventana**, tucán, hojas | 3.500 monedas |
| `Bus_Paletero` | Paletero | carrito de helados: un cono gigante, paletas, toldo, campanita | 5.000 monedas |
| `Bus_Trasnocho` | Trasnocho | bus zombi, de risa: parches cosidos, trompa con dientes, un ojo caído, manos que salen por las ventanas | 7.500 monedas |
| `Bus_Greca` | Greca | **locomotora cafetera**: una greca de café de cobre hecha máquina de vapor | 9.000 monedas |
| `Bus_Batiscafo` | Batiscafo | **submarino con ruedas**: escotillas, periscopio, hélice, un pez asomado | 10.500 monedas |
| `Bus_Rugido` | Rugido | **dinosaurio**: cabeza, cresta y cola; los pasajeros van en la barriga | 12.000 monedas |
| `Bus_Tuerca` | Tuerca | **robot** que se volvió bus: cara de pantalla, brazos, antenas | se gana en F050 |

## Reparto
| Zona | Dueño |
|---|---|
| Los siete vehículos: modelos, texturas, iconos `Bus_*`, láminas `Inicio_Bus_*` | **Arte Buses** |
| El mundo de Ruta 3013: modelos `*_F`, texturas, láminas y postales, iconos que no son de bus | **Arte Futuro** |
| Código, tableros, guion, textos, sonido, editor, pruebas y documentos | Principal |

- `ArtSource/Blender/scripts/r13_materiales.py` es de los dos: cada uno añade **al final su propio bloque** (`MATERIALES.update({...})` o como esté hecho hoy) con
  ediciones pequeñas, sin reordenar ni reescribir lo del otro. `materiales.json` se vuelve a escribir entero en cada exportación: si una salida tuya pisa
  un material del otro, se arregla volviendo a exportar; el principal lo regenera al final.
- Guiones nuevos en archivos nuevos (`r13_buses3.py`, `r13_futuro.py`, `r13_iconos3.py` es de Arte Futuro…). **No se cambia ni se reexporta ningún modelo que ya exista.**
- Cada uno entrega con `ArtSource/Renders/` (hojas de muestra) y añade su parte a `ArtSource/Renders/laminas.md` si mide algo (faros, ruedas, sitios).

## Contrato de arte de Ruta 3013
Regla del código: para un modelo `X` en este mundo se usa `X_F` si existe y si no `X`. Mismas medidas, mismo pivote y **misma orientación** que su original.

**Piezas del tablero** (se miran a 1 celda ≈ 120–170 px): `Suelo_Fijo_F`, `Losa_Movil_F` (con el material `M_MarcoDorado` en el marco: el código lo cambia de color),
`Via_Recta_F`, `Via_Codo_F`, `Via_Tope_F`, `Via_Cruce_F`, `Glorieta_F`, `Glorieta_Cierre_F`, `Rio_F` (el vacío: un río de noche estrellada que corre), `Rio_Boca_F` si hace falta,
`Puente_Rio_F` (puente de luz, norte-sur) y **`Agujero_F`**: celda entera, con la vía entrando por el **norte** como `Via_Tope`, que se hunde en un hoyo negro con su remolino y un
aro de luz en un material propio `M_AroAgujero` (blanco; el código lo tiñe por parejas). Nada de otra pieza debe confundirse con él.
Además un hijo llamado `Remolino` (disco plano con su textura) que el código hace girar.

**Paradas**: `Pieza_F` (cápsula que flota, ~0,3 de celda), `Paradero_F` si mejora, `Isla_Casita_F` (casa de bahareque del futuro, misma huella que `Isla_Casita_A`) e islas `Isla_Holo_F`, `Isla_Palma_F`.

**Alrededores**: suelo `M_SueloFuturo` (repite sin costura, sustituye a `M_Hierba`) y `M_SurcoFuturo` (sustituye a `M_Follaje` en las lomas); bajos `Deco_Cupula_F`, `Deco_Cristal_F`,
`Deco_Antena_F`, `Deco_Cafeto_F`, `Deco_Dron_F`; altos `Palma_Luz_A_F`, `Palma_Luz_B_F`, `Torre_F`; fondo `Loma_F`; esquina `Cafeto_Grande_F`; lado `Cascada_F` (agua que sube); llegada `Terminal_F`
(la terminal 13 en 3013, misma huella que `Terminal`).

**Láminas** (mismos tamaños y mismo método que las que ya hay): `Futuro_Fondo` y `Futuro_Frente` (portada, como `Terror_Fondo`/`Terror_Frente`: 1290×2796, el título va arriba y los botones abajo),
`Postal_Futuro` (el final: el bus sale del hoyo negro a la noche de siempre, la terminal encendida) y `Postal_Vuelta` (final de T150: el nocturno estacionado al amanecer frente al pueblo
que volvió al mapa, los doce bajándose con sus cosas). Postales 1440×1052, como `Postal_Curva`.

**Iconos**: `Ruta3013` (para el Inicio, junto a `Curva32`: 1024 como él), `Pieza` (para la cuenta, como `Hoja`), `Registro` (el papel que se lee, en versión futura) y `Gratis` (para el peaje: la talanquera arriba con una cinta, junto a `Peaje`).
