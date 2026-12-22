// Lo que dejan los buses Elementos en la carretera: 0 fuego, 1 olas y espuma, 2 corriente. uv.x va del bus (0) a la cola (1); el alfa del vertice la apaga.
Shader "Ruta13/Estela"
{
    Properties
    {
        [MainTexture] _Ruido ("Ruido (a)", 2D) = "gray" {}
        [HDR] _Fuera ("Orilla", Color) = (1,0.2,0.02,1)
        [HDR] _Dentro ("Medio", Color) = (1,0.55,0.05,1)
        [HDR] _Nucleo ("Nucleo", Color) = (1,0.95,0.55,1)
        _Tipo ("0 fuego, 1 agua, 2 rayo", Float) = 0
        _Vel ("Rapidez", Float) = 1
        _Cuerpo ("Cuanto tapa", Range(0,1)) = 0.5
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-20" }
        Pass
        {
            Blend One OneMinusSrcAlpha  ZWrite Off  Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Llama.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _Ruido_ST; half4 _Fuera, _Dentro, _Nucleo; half _Tipo, _Vel, _Cuerpo;
            CBUFFER_END
            TEXTURE2D(_Ruido); SAMPLER(sampler_Ruido);
            struct A { float4 p:POSITION; float2 uv:TEXCOORD0; half4 c:COLOR; };
            struct V { float4 p:SV_POSITION; float2 uv:TEXCOORD0; half c:TEXCOORD1; };
            V Vert(A i) { V o; o.p = TransformObjectToHClip(i.p.xyz); o.uv = i.uv; o.c = i.c.a; return o; }
            half R(float2 q) { return SAMPLE_TEXTURE2D(_Ruido, sampler_Ruido, q).a * 2 - 1; }
            half4 Frag(V i):SV_Target
            {
                float t = _Time.y * _Vel, x = i.uv.x; half y = i.uv.y * 2 - 1; half4 c;
                if (_Tipo < 0.5) { float2 a, b; LlamaRuido(float2(y, x), 0.37, t * 1.3, a, b); c = LlamaColor(float2(y, x * 0.94 + 0.05), R(a), R(b), _Fuera, _Dentro, _Nucleo); }
                else if (_Tipo < 1.5)
                {   // dos crestas que se abren en V, con espuma rota y agua clara en medio
                    half n = R(float2(x * 1.6 - t * 0.55, y * 0.45)), m = R(float2(x * 3.1 - t * 0.9, y * 0.9 + 0.3)); half abre = 0.34 + 0.50 * sqrt(x) + n * 0.10, cresta = 1 - smoothstep(0.05, 0.22 + 0.10 * x, abs(abs(y) - abre)), burb = smoothstep(0.30, 0.55, m + n * 0.4) * (1 - smoothstep(abre * 0.7, abre, abs(y)));
                    half agua = (1 - smoothstep(abre - 0.12, abre, abs(y))) * (0.42 + 0.25 * m); half3 k = lerp(_Dentro.rgb, _Nucleo.rgb, saturate(cresta + burb)); half a = saturate(agua + cresta * 0.95 + burb * 0.7); c = half4(k, a * saturate((1 - x) * 1.6) * smoothstep(0, 0.05, x));
                }
                else
                {   // dos hilos quebrados que cambian a saltos
                    float s = floor(t * 13) * 0.173; half a1 = R(float2(x * 0.85 + s, 0.21 + s)) * 0.85 + R(float2(x * 2.6 - s, 0.63)) * 0.30, a2 = R(float2(x * 0.95 - s * 1.7, 0.77)) * 0.85 + R(float2(x * 2.9 + s, 0.41 + s)) * 0.30;
                    half d = min(abs(y - a1), abs(y - a2) * 1.25); half hilo = 1 - smoothstep(0.02, 0.10, d), halo = exp(-d * 4.6); c = half4(_Fuera.rgb * halo + _Dentro.rgb * halo * halo + _Nucleo.rgb * hilo, saturate(halo + hilo) * saturate((1 - x) * 1.8) * (1 - y * y * 0.6)); 
                }
                half k2 = c.a * i.c; return half4(c.rgb * k2, k2 * _Cuerpo);
            }
            ENDHLSL
        }
    }
}
