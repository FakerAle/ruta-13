# Ruta 13 · Segunda entrega (20 dic 2026) — reparto y contrato

El dueño jugó hasta el nivel 28 y le encantó el juego, pero ganó 26 de 28 con el mínimo exacto de giros: **es demasiado fácil**.
Sigue valiendo todo lo de `Docs/Contrato.md` (estilo, sin sombras, nada de internet, nada de commits, Blender en segundo plano,
un solo dueño por carpeta, el editor lo maneja solo el principal) salvo lo que aquí cambie.

## Qué pidió (resumen fiel)
1. Historia con más dificultad: fácil del 1 al 5, se nota desde el 10, mapas más largos. **Que no sobren piezas: todas se usan.**
2. Las casitas y los paraderos sirven: el bus llega, **sube gente** y sigue hasta la casa grande. Puentes y caminos raros.
3. Pistas y deshacer gastan monedas, con **3 repeticiones (deshacer) gratis en cada nivel**. Un paquete barato de ayudas.
4. 1–130 gratis. Compra de 4.900 COP para seguir hasta el 300, otra de 4.900 hasta el 700 y otra de 4.900 hasta el 1000. La historia del 130 cierra y
   la compra la continúa.
5. **Modo de terror**: 100 niveles muy difíciles, historia alterna, se abre al ganar el nivel 30. Se recogen hojas que cuentan la historia.
   Se elige hacia dónde se mueve la ficha. Equivocarse en dos movimientos ya es perder.
6. Inicio: escudo al centro, **modo de terror arriba a la derecha y ranking arriba a la izquierda**. Radio partida en dos historias.
7. Ranking con nombre y en qué nivel va cada uno, para los dos modos.
8. Dos buses nuevos muy llamativos. La historia más seguida. Animaciones de la gente subiendo.
9. Lo demás se queda como está: le gusta.

## Nombres
- Modo de terror: **«La curva 32»** (papá enseñó a contar 31 curvas en la carretera vieja; una noche alguien contó 32). Interno: viaje `curva32`, niveles `T001`–`T100`.
- Historia: temporadas 1 «El último viaje» (N001–N130), 2 «Hasta el mar» (N131–N300), 3 «La saca del correo» (N301–N700), 4 «La ruta nueva» (N701–N1000).
- Entre temporadas hay un **peaje** (una caseta en el mapa). Comprar = pagar el peaje. Sin cobros reales: tienda simulada, como hasta ahora.

## Reglas nuevas del tablero (Nucleo, las escribe el principal)
- Gana quien une salida y meta **usando todas las losas** y pasando por las paradas en orden. Si llega a la meta y faltan losas, el bus no sale y se dice cuántas faltan.
- **Casita** y **glorieta**: celda fija con vía redonda; el bus entra por cualquier lado y sale por cualquier otro, una sola vez. La casita además es parada (sube gente).
- **Paradero**: parada en una celda de vía normal. **Cruce**: se pasa dos veces, una en cada sentido. **Puente**: recta fija sobre el agua.
- **Cadena**: losas amarradas; al girar una giran también sus vecinas de cadena (en terror, al revés: «espejo»).
- Solo terror: se elige girar a la izquierda o a la derecha; **losas sueltas** que se deslizan a un hueco vecino; **losas agrietadas** que aguantan un solo movimiento; **hojas** numeradas en vez de pasajeros.

## Contrato de código (Sistemas programa contra esto)
```csharp
// Ruta13.Nucleo
enum Viaje { Historia, Curva32 }
Nivel: string Id; Viaje Viaje; bool EsExtra; int Numero; int Capitulo;   // capítulo dentro de su viaje: historia 1..55, terror 1..10, extras el suyo
       int Minimo, Limite; ...
Catalogo (reemplaza a la lista de niveles): IReadOnlyList<string> Ids; Nivel Buscar(string id) (lo arma la primera vez que se pide; null si no existe);
       bool Existe(string id); static Catalogo Leer(string texto)        // Resources/Datos/tableros.txt, una línea por nivel
Viajes (estático): 
       sealed class Temporada { int Numero, Desde, Hasta, PorCapitulo, PrimerCapitulo, Capitulos; }
       Temporadas = 1: 1-130 de 13 en 13 (cap. 1-10) · 2: 131-300 de 17 (cap. 11-20) · 3: 301-700 de 20 (cap. 21-40) · 4: 701-1000 de 20 (cap. 41-55)
       NivelesHistoria = 1000; NivelesTerror = 100; TerrorPorCapitulo = 10; TerrorSeAbreEn = 30; Extras = 10
       int CapituloDe(string id); (int desde,int hasta) Rango(Viaje v, int capitulo); Temporada TemporadaDe(int numeroHistoria); string Id(Viaje v, int numero)
Intento: sigue igual para la historia (Girar(celda), Deshacer, AgregarGiros, Pista, Guardar/Cargar) y suma Mover(celda, Accion) para el terror.
```
`Assets/Ruta13/Scripts/Nucleo/**` y `Resources/Datos/tableros.txt` son del **principal** en esta entrega. `Servicios/**`, `Sonido/**`, `Tests/**` y
`textos.json`, `economia.json`, `radio.json` son de **Sistemas** (el guion en español lo escribe el principal en `Data/guion/*.txt`; Sistemas lo pasa a los JSON y traduce a en/pt).
