// Fuego y espuma por codigo: una lengua que sube, se quiebra y se parte. Lo usan Ruta13/Llama (mundo), Ruta13/Estela (carretera) y Ruta13/UI/Llama (interfaz).
// q.x de -1 a 1 (a lo ancho), q.y de 0 (raiz) a 1 (punta). n1 y n2: ruido de -1 a 1 ya leido con LlamaRuido.
#ifndef R13_LLAMA
#define R13_LLAMA
void LlamaRuido(float2 q, float fase, float t, out float2 a, out float2 b) { a = float2(q.x * 0.30 + fase * 1.31, q.y * 0.42 - t * 0.62 + fase); b = float2(q.x * 0.55 + fase * 2.17, q.y * 0.85 - t * 1.15 + fase * 0.7); }
half4 LlamaColor(float2 q, half n1, half n2, half4 fuera, half4 dentro, half4 nucleo)
{
    half y = q.y, x = q.x + (n1 * 0.62 + n2 * 0.34) * y; half ancho = 0.82 * pow(saturate(1 - y), 0.72) * sqrt(saturate(0.03 + y * 4.2)) * (1 + n2 * 0.30 * y) - 0.10 * y * saturate(n2 + 0.2);
    half d = 1 - abs(x) / max(ancho, 0.001), a = smoothstep(0.0, 0.24, d) * smoothstep(0, 0.06, y) * saturate((1 - y) * 6), calor = d * (1.08 - y) + n1 * 0.14;
    half3 c = lerp(fuera.rgb, dentro.rgb, smoothstep(0.10, 0.36, calor)); c = lerp(c, nucleo.rgb, smoothstep(0.42, 0.74, calor)); return half4(c, a);
}
// Un salpicon: una corona redonda de agua que arriba se rompe en goterones, con la espuma blanca en los bordes.
half4 AguaColor(float2 q, half n1, half n2, half4 fuera, half4 dentro, half4 nucleo)
{
    float2 e = float2(q.x, q.y < 0.24 ? (q.y - 0.24) * 4.0 : (q.y - 0.24) * 1.32); half r = length(e), d = 0.80 - r + (n2 * 0.62 + n1 * 0.30) * saturate(0.25 + q.y * 1.5);
    half a = smoothstep(0.02, 0.16, d) * smoothstep(1, 0.78, abs(q.x)) * smoothstep(1, 0.80, q.y), borde = 1 - smoothstep(0.10, 0.40, d); half3 c = lerp(lerp(dentro.rgb, fuera.rgb, saturate(0.55 - q.y * 1.6)), nucleo.rgb, saturate(borde * 0.85 + smoothstep(0.35, 0.8, q.y) * 0.6)); return half4(c, a * (0.62 + 0.38 * borde));
}
#endif
