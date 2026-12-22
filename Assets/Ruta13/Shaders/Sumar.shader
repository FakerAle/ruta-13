// Luz aditiva para la interfaz: halos de farol, chispas, luciernagas.
Shader "Ruta13/UI/Sumar"
{
    Properties { [PerRendererData] _MainTex ("Textura", 2D) = "white" {}
        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255 }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" "CanUseSpriteAtlas"="True" }
        Stencil { Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask] }
        Cull Off ZWrite Off ZTest [unity_GUIZTestMode] Blend SrcAlpha One ColorMask RGB
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_local _ UNITY_UI_CLIP_RECT
            #include "UnityCG.cginc"
            #include "UnityUI.cginc"
            struct A { float4 v : POSITION; float4 c : COLOR; float2 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; half4 c : COLOR; float2 uv : TEXCOORD0; float4 w : TEXCOORD1; };
            sampler2D _MainTex; float4 _ClipRect;
            V vert(A i) { V o; o.p = UnityObjectToClipPos(i.v); o.c = i.c; o.uv = i.uv; o.w = i.v; return o; }
            half4 frag(V i) : SV_Target
            {
                half4 c = tex2D(_MainTex, i.uv) * i.c;
                #ifdef UNITY_UI_CLIP_RECT
                c.a *= UnityGet2DClipping(i.w.xy, _ClipRect);
                #endif
                return c;
            }
            ENDCG
        }
    }
}
