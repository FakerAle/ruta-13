// Superficie general de Ruta 13: PBR de URP + oclusion horneada en el color del vertice,
// viento por altura, bruma hacia el norte del tablero y borde de luna.
Shader "Ruta13/Superficie"
{
    Properties
    {
        [MainTexture] _BaseMap ("Color", 2D) = "white" {}
        [MainColor] _BaseColor ("Tinte", Color) = (1,1,1,1)
        [Normal] _NormalMap ("Normal", 2D) = "bump" {}
        _NormalFuerza ("Fuerza normal", Range(0,2)) = 1
        _Metal ("Metal", Range(0,1)) = 0
        _Brillo ("Brillo", Range(0,1)) = 0.3
        _TonoA ("Tono A", Color) = (1,1,1,1)
        _TonoB ("Tono B", Color) = (1,1,1,1)
        _TonoEscala ("Escala del tono", Float) = 1
        [HDR] _Emision ("Emision", Color) = (0,0,0,1)
        _EmisionMap ("Mapa de emision", 2D) = "white" {}
        _BrilloAlfa ("Brillo en el alfa del color", Float) = 0
        _AlfaVertice ("Alfa del vertice", Float) = 0
        _Corre ("UV por segundo", Vector) = (0,0,0,0)
        _Oclusion ("Oclusion del vertice", Range(0,1)) = 1
        _Borde ("Luz de borde", Range(0,2)) = 0.35
        _Viento ("Viento", Range(0,1)) = 0
        [Toggle(_UV_MUNDO)] _UvMundo ("UV del mundo (xz)", Float) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Caras ("Caras", Float) = 2
        _Corte ("Corte alfa", Range(0,1)) = 0
        [Enum(UnityEngine.Rendering.BlendMode)] _Src ("Src", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _Dst ("Dst", Float) = 0
        _ZW ("ZWrite", Float) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            float4 _Corre;
            half4 _BaseColor;
            half4 _Emision;
            half4 _TonoA, _TonoB;
            float _TonoEscala;
            half _NormalFuerza, _Metal, _Brillo, _Oclusion, _Borde, _Viento, _UvMundo, _Caras, _Corte, _Src, _Dst, _ZW, _BrilloAlfa, _AlfaVertice;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        TEXTURE2D(_NormalMap); SAMPLER(sampler_NormalMap);
        TEXTURE2D(_EmisionMap); SAMPLER(sampler_EmisionMap);
        // Globales: bruma del tablero y direccion de vista en la proyeccion oblicua.
        half4 _R13_Bruma;      // rgb color, a fuerza maxima
        float4 _R13_BrumaZ;    // x inicio, y fin (z del mundo), z bruma por altura baja
        float4 _R13_Vista;     // xyz direccion hacia la camara, w=1 si se usa
        float4 _R13_Rafaga;    // x fuerza, y velocidad

        float3 Mecer(float3 posOS, float3 posWS)
        {
            float h = max(0, posOS.y);
            float f = _Viento * _R13_Rafaga.x * h * sqrt(h);
            float t = _Time.y * _R13_Rafaga.y;
            float a = sin(t * 1.3 + posWS.x * 0.9 + posWS.z * 0.7) + 0.5 * sin(t * 2.9 + posWS.x * 2.1);
            float b = cos(t * 1.1 + posWS.z * 1.1);
            posWS.xz += float2(a, b * 0.5) * f * 0.06;
            return posWS;
        }
        // El verde no es uno solo: dos tintes que se mezclan despacio por el mundo (por vertice, casi gratis).
        half3 Tono(float3 w)
        {
            float2 q = w.xz * _TonoEscala;
            half v = 0.5 + 0.28 * sin(q.x * 0.9 + 1.3 * sin(q.y * 0.7)) + 0.22 * sin(q.y * 1.3 + q.x * 0.55 + 2.1);
            return lerp(_TonoA.rgb, _TonoB.rgb, v);
        }
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode"="UniversalForward" }
            Cull [_Caras]
            Blend [_Src] [_Dst]
            ZWrite [_ZW]
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma target 3.0
            #pragma shader_feature_local _UV_MUNDO
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BLENDING
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            struct A { float4 p:POSITION; float3 n:NORMAL; float4 t:TANGENT; float2 uv:TEXCOORD0; half4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 p:SV_POSITION; float2 uv:TEXCOORD0; float3 w:TEXCOORD1; half3 n:TEXCOORD2; half4 t:TEXCOORD3; half4 c:COLOR; half fog:TEXCOORD4; half3 sh:TEXCOORD5; half3 tono:TEXCOORD6; UNITY_VERTEX_OUTPUT_STEREO };

            V Vert(A i)
            {
                V o = (V)0;
                UNITY_SETUP_INSTANCE_ID(i);
                o.w = Mecer(i.p.xyz, TransformObjectToWorld(i.p.xyz));
                o.p = TransformWorldToHClip(o.w);
                o.n = TransformObjectToWorldNormal(i.n);
                o.t = half4(TransformObjectToWorldDir(i.t.xyz), i.t.w * GetOddNegativeScale());
                #ifdef _UV_MUNDO
                o.uv = o.w.xz * _BaseMap_ST.xy + _BaseMap_ST.zw;
                #else
                o.uv = TRANSFORM_TEX(i.uv, _BaseMap) + frac(_Corre.xy * _Time.y);
                #endif
                o.c = i.c;
                o.tono = Tono(o.w);
                o.fog = ComputeFogFactor(o.p.z);
                o.sh = SampleSHVertex(o.n);
                return o;
            }

            half4 Frag(V i, bool frente : SV_IsFrontFace) : SV_Target
            {
                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                half alfa = lerp(tex.a, 1, _BrilloAlfa) * _BaseColor.a * lerp(1, i.c.a, _AlfaVertice);
                clip(alfa - _Corte);
                half ao = lerp(1, i.c.g, _Oclusion);
                half3 n = normalize(i.n) * (frente ? 1 : -1);
                #ifdef _UV_MUNDO
                half3 tan = half3(1,0,0); half3 bit = half3(0,0,1);
                #else
                half3 tan = normalize(i.t.xyz + half3(1e-4,0,0)); half3 bit = cross(n, tan) * i.t.w;
                #endif
                half3 nt = UnpackNormalScale(SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, i.uv), _NormalFuerza);
                n = normalize(nt.x * tan + nt.y * bit + nt.z * n);

                InputData d = (InputData)0;
                d.positionWS = i.w;
                d.normalWS = n;
                d.viewDirectionWS = _R13_Vista.w > 0.5 ? normalize((half3)_R13_Vista.xyz) : GetWorldSpaceNormalizeViewDir(i.w);
                d.fogCoord = i.fog;
                d.bakedGI = SampleSHPixel(i.sh, n);
                d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.p);
                d.shadowMask = half4(1,1,1,1);

                SurfaceData s = (SurfaceData)0;
                s.albedo = tex.rgb * _BaseColor.rgb * i.tono * lerp(1, ao, 0.45);
                s.metallic = _Metal;
                s.smoothness = _Brillo * lerp(1, tex.a, _BrilloAlfa);
                s.normalTS = nt;
                s.occlusion = ao;
                s.alpha = alfa;
                s.emission = _Emision.rgb * SAMPLE_TEXTURE2D(_EmisionMap, sampler_EmisionMap, i.uv).rgb;
                half4 c = UniversalFragmentPBR(d, s);

                // Borde frio de luna: separa las siluetas sin necesitar sombras.
                half rim = pow(1 - saturate(dot(n, d.viewDirectionWS)), 3) * saturate(n.y * 0.6 + 0.4);
                c.rgb += rim * _Borde * _MainLightColor.rgb * s.albedo * ao * 1.6;

                half bz = saturate((i.w.z - _R13_BrumaZ.x) / max(0.01, _R13_BrumaZ.y - _R13_BrumaZ.x));
                c.rgb = lerp(c.rgb, _R13_Bruma.rgb, bz * bz * _R13_Bruma.a);
                c.rgb = MixFog(c.rgb, i.fog);
                c.a = alfa;
                return c;
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode"="DepthOnly" }
            Cull [_Caras] ColorMask R
            HLSLPROGRAM
            #pragma vertex Vd
            #pragma fragment Fd
            #pragma multi_compile_instancing
            struct Ad { float4 p:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Vd_ { float4 p:SV_POSITION; float2 uv:TEXCOORD0; };
            Vd_ Vd(Ad i) { Vd_ o; UNITY_SETUP_INSTANCE_ID(i); o.p = TransformWorldToHClip(Mecer(i.p.xyz, TransformObjectToWorld(i.p.xyz))); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o; }
            half4 Fd(Vd_ i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a * _BaseColor.a - _Corte); return i.p.z; }
            ENDHLSL
        }
    }
}
