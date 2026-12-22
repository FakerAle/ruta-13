// Luz aditiva con caida suave: halos de farol, marcos que brillan y puntos del recorrido.
Shader "Ruta13/Luz"
{
    Properties
    {
        [MainTexture] _BaseMap ("Forma (a)", 2D) = "white" {}
        [HDR][MainColor] _BaseColor ("Color", Color) = (1,0.75,0.35,1)
        _Titilar ("Titilar", Range(0,1)) = 0
        _Fase ("Fase", Float) = 0
        [Enum(UnityEngine.Rendering.CompareFunction)] _ZT ("ZTest", Float) = 4
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" }
        Pass
        {
            Blend SrcAlpha One  ZWrite Off  Cull Off  ZTest [_ZT]
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _BaseMap_ST; half4 _BaseColor; half _Titilar, _Fase, _ZT;
            CBUFFER_END
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            struct A { float4 p:POSITION; float2 uv:TEXCOORD0; half4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 p:SV_POSITION; float2 uv:TEXCOORD0; half4 c:COLOR; };
            V Vert(A i){ V o; UNITY_SETUP_INSTANCE_ID(i); o.p=TransformObjectToHClip(i.p.xyz); o.uv=TRANSFORM_TEX(i.uv,_BaseMap); 
                half t=1-_Titilar*(0.5+0.25*sin(_Time.y*7.3+_Fase)+0.25*sin(_Time.y*13.1+_Fase*2.3)); o.c=i.c*_BaseColor*half4(1,1,1,t); return o; }
            half4 Frag(V i):SV_Target { half4 t=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv); return half4(i.c.rgb*t.rgb, i.c.a*t.a); }
            ENDHLSL
        }
    }
}
