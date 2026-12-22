// Llamas (y chorros de agua) de los buses Elementos: cada cuadro nace en su punto, mira a la camara y sube derecho; con el bus andando se tumba hacia atras.
Shader "Ruta13/Llama"
{
    Properties
    {
        [MainTexture] _Ruido ("Ruido (a)", 2D) = "gray" {}
        [HDR] _Fuera ("Orilla", Color) = (1,0.2,0.02,1)
        [HDR] _Dentro ("Medio", Color) = (1,0.55,0.05,1)
        [HDR] _Nucleo ("Nucleo", Color) = (1,0.95,0.55,1)
        _Viento ("Hacia donde se tumba (mundo)", Vector) = (0,0,0,0)
        _Marcha ("Marcha", Range(0,1)) = 0
        _Vel ("Rapidez", Float) = 1
        _Agua ("Agua", Float) = 0
        _Cuerpo ("Cuanto tapa", Range(0,1)) = 0.7
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+5" }
        Pass
        {
            Blend One OneMinusSrcAlpha  ZWrite Off  Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Llama.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _Ruido_ST; half4 _Fuera, _Dentro, _Nucleo; float4 _Viento; half _Marcha, _Vel, _Cuerpo, _Agua;
            CBUFFER_END
            TEXTURE2D(_Ruido); SAMPLER(sampler_Ruido);
            struct A { float4 p:POSITION; float2 uv:TEXCOORD0; float4 d:TEXCOORD1; }; // d = ancho, alto, fase, 1 si solo arde andando
            struct V { float4 p:SV_POSITION; float2 q:TEXCOORD0; float4 n:TEXCOORD1; };
            V Vert(A i)
            {
                V o; float3 w = TransformObjectToWorld(i.p.xyz); float esc = length(float3(UNITY_MATRIX_M._m00, UNITY_MATRIX_M._m10, UNITY_MATRIX_M._m20)), t = _Time.y * _Vel;
                float late = 1 + 0.10 * sin(t * 9 + i.d.z * 40) + 0.06 * sin(t * 17 + i.d.z * 71), k = lerp(1, _Marcha, i.d.w); float2 s = i.d.xy * esc * k;
                w += UNITY_MATRIX_V[0].xyz * (i.uv.x * s.x * 0.5) + float3(0, i.uv.y * s.y * late, 0) + _Viento.xyz * (i.uv.y * i.uv.y * s.y) + UNITY_MATRIX_V[2].xyz * (0.03 * esc);
                o.p = TransformWorldToHClip(w); o.q = i.uv; LlamaRuido(i.uv, i.d.z, t, o.n.xy, o.n.zw); return o;
            }
            half4 Frag(V i):SV_Target
            {
                half n1 = SAMPLE_TEXTURE2D(_Ruido, sampler_Ruido, i.n.xy).a * 2 - 1, n2 = SAMPLE_TEXTURE2D(_Ruido, sampler_Ruido, i.n.zw).a * 2 - 1;
                half4 c = _Agua > 0.5 ? AguaColor(i.q, n1, n2, _Fuera, _Dentro, _Nucleo) : LlamaColor(i.q, n1, n2, _Fuera, _Dentro, _Nucleo); return half4(c.rgb * c.a, c.a * _Cuerpo);
            }
            ENDHLSL
        }
    }
}
