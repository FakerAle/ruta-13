// Textura sin luz: visto de las paradas y lamina de fondo del garaje.
Shader "Ruta13/Plano"
{
    Properties { [MainTexture] _BaseMap ("Textura", 2D) = "white" {} [MainColor] _BaseColor ("Color", Color) = (1,1,1,1) _ZW ("Escribe profundidad", Float) = 0 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha  ZWrite [_ZW]  Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST; half4 _BaseColor; half _ZW;
            CBUFFER_END
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            struct A { float4 p:POSITION; float2 uv:TEXCOORD0; };
            struct V { float4 p:SV_POSITION; float2 uv:TEXCOORD0; };
            V Vert(A i){ V o; o.p=TransformObjectToHClip(i.p.xyz); o.uv=TRANSFORM_TEX(i.uv,_BaseMap); return o; }
            half4 Frag(V i):SV_Target { return SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv)*_BaseColor; }
            ENDHLSL
        }
    }
}
