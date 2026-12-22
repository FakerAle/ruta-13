# Ruta 13 · Contrato de trabajo entre los tres (19 dic 2026)

Juego nuevo de JAMS Technologies. **No es Pixel Blox**: nada de bloques/voxel, nada de su interfaz ni de su animación.
Pixel Blox (`/Users/alejo/Documents/juegos APP NIños/ArmyRush/.claude/worktrees/nuevo-proyecto-videojuego-ee0d93`)
solo se LEE como ejemplo de cómo se resolvió una cosa técnica (compras, anuncios, guardado). No se escribe allí nunca.

Lectura obligatoria: `Docs/Documento_maestro.txt` (texto del PDF, páginas 1-22) y las tres imágenes de
`ArtSource/Reference/` (01_Terminal, 02_Tutorial, 03_Pantallas). **Esas imágenes son la vara de medir de la calidad.**

## Reglas
- Español en nombres de archivos, textos del juego, informes y comentarios. Rutas sin tildes ni ñ.
- Carpeta del proyecto: `/Users/alejo/Documents/Ruta13` (Unity 6000.3.29f1, URP 17.3, móvil vertical 9:16, iOS + Android).
- **El editor de Unity de este proyecto lo maneja solo el agente principal.** Nadie más abre, cierra ni da Play.
- Hay otro Unity abierto (Pixel Blox): no tocarlo. El Mac tiene 16 GB: un solo Blender a la vez por agente, sin dejar procesos colgados.
- Nadie descarga nada de internet. Nada de Meshy sin que el principal lo autorice con su costo.
- Nadie hace `git commit`: lo hace el principal.
- Nada de capturas del escritorio ni de abrir ventanas delante del usuario: Blender siempre en segundo plano (`-b`).
- Los originales de `/Users/alejo/Downloads/Ruta_13` no se tocan.

## Quién es dueño de qué
| Zona | Dueño |
|---|---|
| `ArtSource/**`, `Assets/Ruta13/Art/**` | Arte |
| `Assets/Ruta13/Scripts/Nucleo/**`, `Scripts/Servicios/**`, `Scripts/Sonido/**`, `Tests/**`, `Resources/Datos/**` | Sistemas |
| `Assets/Ruta13/Scripts/Juego/**`, `Scripts/UI/**`, `Editor/**`, `Shaders/**`, `Scenes/**`, `Settings/**`, `ProjectSettings`, `Packages` | Principal |

## Decisiones ya tomadas
1. **Tablero en 3D real, visto desde arriba con proyección oblicua.** Cámara ortográfica cenital con cizalla: el suelo se ve
   sin deformar (celdas cuadradas, como en el concepto del nivel 126) y la altura de los objetos se proyecta hacia arriba de la
   pantalla (~0,6 de la altura). Así se ven a la vez el techo y la fachada SUR de casas, bus y plantas.
2. **Una celda = 1 unidad.** Norte = +Z de Unity (arriba en pantalla), este = +X. Pivote en el centro de la celda, y = 0 a ras de suelo.
3. **Piezas móviles = losas levantadas con marco dorado; piezas fijas = terreno a ras.** Se distinguen por la forma, también en gris.
4. **Sin sombras en tiempo real** (regla del dueño). La profundidad se hornea: oclusión ambiental en el color de los vértices y
   en las texturas, luz cálida de faroles contra noche azul, niebla y brillo (bloom).
5. Pantallas con cámara fija (radio, inicio, garaje, tienda, postales) = láminas renderizadas en Blender por capas con alfa,
   más animación en Unity (lluvia, niebla, luces que titilan, hojas que se mueven). El bus del garaje es 3D real y se gira.
6. Compras, anuncios y acceso con Google/Apple: interfaces con un proveedor SIMULADO. Nada real, nada de credenciales.

## Contrato de arte
- Modelos: `Assets/Ruta13/Art/Modelos/<Nombre>.fbx`. Fuente editable: `ArtSource/Blender/*.blend` + los `.py` que los generan.
- En Blender: norte = +Y, este = +X, arriba = +Z, 1 unidad = 1 celda. FBX con `axis_forward='-Z', axis_up='Y'`, `apply_unit_scale=True`,
  `apply_scale_options='FBX_SCALE_ALL'`, `bake_space_transform=True`, transformaciones aplicadas, para que en Unity entren con escala 1
  y rotación 0 (y +Y de Blender quede en +Z de Unity: comprobarlo con la regla de ejes, si sale al revés girar 180° antes de exportar y anotarlo).
- **Materiales por nombre**: cada material de Blender se llama `M_<Algo>` y su ficha va en `Assets/Ruta13/Art/materiales.json`:
  `{"M_Asfalto": {"color":"#2B2D36","metal":0,"brillo":0.45,"emision":"#000000","fuerza":0,"textura":"Asfalto_C.png","normal":"Asfalto_N.png","mosaico":[1,1],"alfa":1}}`.
  El principal crea los materiales de Unity a partir de ese archivo. `color` en sRGB.
- **Oclusión ambiental horneada en el color de los vértices** (atributo `Col`, tipo BYTE_COLOR por esquina, blanco = sin ocluir, mínimo ~0,35),
  con suficientes cortes en la malla para que se lea suave. Se exporta en el FBX.
- Texturas en `Assets/Ruta13/Art/Texturas/` PNG: `_C` color, `_N` normal (OpenGL, +Y). 1024 las de suelo, 512 las pequeñas. Que repitan sin costura.
- Láminas en `Assets/Ruta13/Art/Laminas/` PNG 1290×2796 (con alfa las que van por delante).
- Cada entrega: FBX + texturas + entrada en `materiales.json` + render de muestra en `ArtSource/Renders/`. Mirar los renders propios
  al lado de la referencia y corregir **antes** de darlos por buenos.

## Contrato de código
- C# 9, `namespace Ruta13.*`. Nombres en español sin tildes. Sin paquetes de terceros.
- `Scripts/Nucleo/` = asmdef `Ruta13.Nucleo` con `noEngineReferences: true` (C# puro, probado fuera de Unity).
- `Scripts/Servicios/` = asmdef `Ruta13.Servicios` (referencia Nucleo). `Scripts/Sonido/` = asmdef `Ruta13.Sonido`.
- `Scripts/Juego` y `Scripts/UI` = asmdef `Ruta13.Juego` (referencia a todos).
