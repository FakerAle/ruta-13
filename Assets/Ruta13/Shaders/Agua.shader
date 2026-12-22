// Agua del rio y cascada: ruido que corre, destellos de luna y espuma.
Shader "Ruta13/Agua"
{
    Properties
    {
        [MainColor] _BaseColor ("Hondo", Color) = (0.05,0.2,0.32,1)
        _Claro ("Claro", Color) = (0.25,0.62,0.78,1)
        _Espuma ("Espuma", Color) = (0.85,0.95,1,1)
        _Corriente ("Corriente (xy) escala (zw)", Vector) = (0.35,0.02,2.4,5)
        _Cantidad ("Cantidad de espuma", Range(0,1)) = 0.35
        [Toggle(_UV_MODELO)] _UvModelo ("Usar UV del modelo", Float) = 0
        _BaseMap ("sin uso", 2D) = "white" {}
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local _UV_MODELO
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor, _Claro, _Espuma; float4 _Corriente; half _Cantidad, _UvModelo; float4 _BaseMap_ST;
            CBUFFER_END
            half4 _R13_Bruma; float4 _R13_BrumaZ;
            struct A { float4 p:POSITION; float2 uv:TEXCOORD0; half4 c:COLOR; };
            struct V { float4 p:SV_POSITION; float2 uv:TEXCOORD0; float3 w:TEXCOORD1; half4 c:COLOR; };
            float h21(float2 p){ p = frac(p*float2(123.34,345.45)); p += dot(p,p+34.345); return frac(p.x*p.y); }
            float ruido(float2 p){ float2 i=floor(p), f=frac(p); f=f*f*(3-2*f);
                return lerp(lerp(h21(i),h21(i+float2(1,0)),f.x), lerp(h21(i+float2(0,1)),h21(i+float2(1,1)),f.x), f.y); }
            V Vert(A i){ V o; o.w=TransformObjectToWorld(i.p.xyz); o.p=TransformWorldToHClip(o.w); o.c=i.c;
                #ifdef _UV_MODELO
                o.uv=i.uv;
                #else
                // El rio corre a lo largo del eje X del objeto, para que gire con la pieza.
                float3 ax=normalize(TransformObjectToWorldDir(float3(1,0,0))); float3 az=normalize(TransformObjectToWorldDir(float3(0,0,1)));
                o.uv=float2(dot(o.w,ax),dot(o.w,az));
                #endif
                return o; }
            half4 Frag(V i):SV_Target
            {
                float2 u=i.uv*_Corriente.zw; float2 v=_Corriente.xy*_Time.y*_Corriente.zw;
                float a=ruido(u-v); float b=ruido(u*2.1-v*1.6+7.3); float c=ruido(u*4.3-v*2.1+3.1);
                float n=a*0.55+b*0.3+c*0.15;
                half3 col=lerp(_BaseColor.rgb,_Claro.rgb,smoothstep(0.3,0.75,n));
                float e=smoothstep(1-_Cantidad*0.62,1-_Cantidad*0.62+0.07,n+c*0.22);
                col=lerp(col,_Espuma.rgb,e*0.85);
                float brillo=pow(saturate(b*c*1.9),6);
                col+=brillo*_MainLightColor.rgb*1.4;
                col*=lerp(0.55,1,i.c.g);
                half bz=saturate((i.w.z-_R13_BrumaZ.x)/max(0.01,_R13_BrumaZ.y-_R13_BrumaZ.x));
                col=lerp(col,_R13_Bruma.rgb,bz*bz*_R13_Bruma.a);
                return half4(col,1);
            }
            ENDHLSL
        }
    }
}
