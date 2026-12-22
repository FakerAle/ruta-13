// Paneles y botones de la interfaz dibujados con distancia: esquinas redondas, filo, brillo y degradado
// nitidos a cualquier tamano. Los datos viajan en los canales UV (ver PanelR13.cs), asi todo se agrupa.
Shader "Ruta13/UI/Panel"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite", 2D) = "white" {}
        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255
        _ColorMask ("Color Mask", Float) = 15
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" "PreviewType"="Plane" }
        Stencil { Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask] }
        Cull Off Lighting Off ZWrite Off ZTest [unity_GUIZTestMode]
        Blend One OneMinusSrcAlpha
        ColorMask [_ColorMask]
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "UnityCG.cginc"
            #include "UnityUI.cginc"
            #pragma multi_compile_local _ UNITY_UI_CLIP_RECT
            struct a { float4 p:POSITION; fixed4 c:COLOR; float4 u0:TEXCOORD0; float4 u1:TEXCOORD1; float4 u2:TEXCOORD2; float4 u3:TEXCOORD3; };
            struct v { float4 p:SV_POSITION; fixed4 c:COLOR; float4 u0:TEXCOORD0; float4 u1:TEXCOORD1; float4 u2:TEXCOORD2; float4 u3:TEXCOORD3; float4 w:TEXCOORD4; };
            float4 _ClipRect;
            v vert(a i){ v o; o.w=i.p; o.p=UnityObjectToClipPos(i.p); o.c=i.c; o.u0=i.u0; o.u1=i.u1; o.u2=i.u2; o.u3=i.u3; return o; }
            float caja(float2 p, float2 b, float r){ float2 q=abs(p)-b+r; return min(max(q.x,q.y),0)+length(max(q,0))-r; }
            // u0.xy posicion local, u0.zw medio tamano; u1.x radio, u1.y filo, u1.z resplandor(px), u1.w brillo superior
            // u2 color del filo; u3 color del resplandor (a fuerza)
            fixed4 frag(v i):SV_Target
            {
                float d=caja(i.u0.xy,i.u0.zw,i.u1.x);
                float aa=max(fwidth(d),0.0001);
                float dentro=saturate(0.5-d/aa);
                float relleno=saturate(0.5-(d+i.u1.y)/aa);
                fixed4 col=i.c;
                // Brillo de vidrio arriba y borde interior claro.
                float ny=(i.u0.y/i.u0.w);
                float tramo=min(i.u0.w*0.9,44); float lustre=smoothstep(0,1,saturate((i.u0.y-(i.u0.w-tramo))/tramo))*i.u1.w;
                col.rgb+=lustre*(0.045+col.rgb*0.75);
                float canto=exp(-abs(d+i.u1.y+1.5)/2.0)*saturate(ny*0.8+0.2)*i.u1.w;
                col.rgb+=canto*0.35;
                fixed4 filo=i.u2; filo.rgb*=lerp(0.72,1.25,saturate(ny*0.5+0.5));
                fixed4 c=lerp(filo,col,relleno);
                c.a*=dentro;
                c.rgb*=c.a;
                if(i.u1.z>0.5){ float g=saturate(1-d/i.u1.z); g=g*g*(1-dentro); c.rgb+=i.u3.rgb*g*i.u3.a*(1-c.a); c.a=max(c.a,g*i.u3.a*0.35); }
                #ifdef UNITY_UI_CLIP_RECT
                c*=UnityGet2DClipping(i.w.xy,_ClipRect);
                #endif
                c*=i.u0.w>0?1:0;
                return c;
            }
            ENDCG
        }
    }
}
