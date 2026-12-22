// La misma llama de Ruta13/Llama, para la lamina del Inicio. uv0: x (-1..1), y (0..1), fase.
Shader "Ruta13/UI/Llama"
{
    Properties { [PerRendererData] _MainTex ("Ruido (a)", 2D) = "gray" {}
        [HDR] _Fuera ("Orilla", Color) = (1,0.2,0.02,1)
        [HDR] _Dentro ("Medio", Color) = (1,0.55,0.05,1)
        [HDR] _Nucleo ("Nucleo", Color) = (1,0.95,0.55,1)
        _Vel ("Rapidez", Float) = 1
        _Agua ("Agua", Float) = 0
        _Cuerpo ("Cuanto tapa", Range(0,1)) = 0.7
        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255 }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Stencil { Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask] }
        Cull Off ZWrite Off ZTest [unity_GUIZTestMode] Blend One OneMinusSrcAlpha ColorMask RGB
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_local _ UNITY_UI_CLIP_RECT
            #include "UnityCG.cginc"
            #include "UnityUI.cginc"
            #include "Llama.hlsl"
            struct A { float4 v : POSITION; float4 c : COLOR; float4 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; half a : COLOR; float2 q : TEXCOORD0; float4 n : TEXCOORD1; float4 w : TEXCOORD2; };
            sampler2D _MainTex; float4 _ClipRect; half4 _Fuera, _Dentro, _Nucleo; half _Vel, _Cuerpo, _Agua;
            V vert(A i) { V o; o.p = UnityObjectToClipPos(i.v); o.a = i.c.a; o.q = i.uv.xy; o.w = i.v; float2 a, b; LlamaRuido(i.uv.xy, i.uv.z, _Time.y * _Vel, a, b); o.n = float4(a, b); return o; }
            half4 frag(V i) : SV_Target
            {
                half n1 = tex2D(_MainTex, i.n.xy).a * 2 - 1, n2 = tex2D(_MainTex, i.n.zw).a * 2 - 1; half4 c = _Agua > 0.5 ? AguaColor(i.q, n1, n2, _Fuera, _Dentro, _Nucleo) : LlamaColor(i.q, n1, n2, _Fuera, _Dentro, _Nucleo); half a = c.a * i.a;
                #ifdef UNITY_UI_CLIP_RECT
                a *= UnityGet2DClipping(i.w.xy, _ClipRect);
                #endif
                return half4(c.rgb * a, a * _Cuerpo);
            }
            ENDCG
        }
    }
}
