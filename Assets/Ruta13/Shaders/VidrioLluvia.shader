// Vidrio de la terminal con lluvia: gotas que resbalan y refractan la lamina del paisaje.
Shader "Ruta13/UI/VidrioLluvia"
{
    Properties
    {
        [PerRendererData] _MainTex ("Paisaje", 2D) = "white" {}
        _Cantidad ("Cantidad", Range(0,1)) = 0.8
        _Relampago ("Relampago", Range(0,1)) = 0
        _Empanado ("Empanado", Range(0,1)) = 0.35
        _Alto ("Alto relativo", Float) = 2.2
        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255
        _ColorMask ("Color Mask", Float) = 15
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" }
        Stencil { Ref [_Stencil] Comp [_StencilComp] Pass [_StencilOp] ReadMask [_StencilReadMask] WriteMask [_StencilWriteMask] }
        Cull Off ZWrite Off ZTest [unity_GUIZTestMode] Blend SrcAlpha OneMinusSrcAlpha ColorMask [_ColorMask]
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "UnityCG.cginc"
            sampler2D _MainTex; float4 _MainTex_TexelSize; half _Cantidad,_Relampago,_Empanado; float _Alto;
            struct a { float4 p:POSITION; fixed4 c:COLOR; float2 uv:TEXCOORD0; };
            struct v { float4 p:SV_POSITION; fixed4 c:COLOR; float2 uv:TEXCOORD0; };
            v vert(a i){ v o; o.p=UnityObjectToClipPos(i.p); o.c=i.c; o.uv=i.uv; return o; }
            // Tecnica propia: carriles verticales; cada uno tiene una gota que baja a tirones y deja un hilo
            // de agua que se seca. La altura del agua se deriva para doblar la imagen de atras.
            float azar(float2 k){ return frac(cos(dot(k,float2(41.71,289.13)))*9137.31); }
            float bajada(float f){ float p=floor(f*5); float q=f*5-p; return (p+q*q*q*(q*(q*6-15)+10))/5; }
            float carril(float2 uv,float ancho,float ritmo,float semilla)
            {
                float col=floor(uv.x/ancho); float altura=0;
                for(int k=-1;k<=1;k++)
                {
                    float c=col+k; float r1=azar(float2(c,semilla)); float r2=azar(float2(c,semilla+17.3)); float r3=azar(float2(c,semilla+31.9));
                    if(r3>_Cantidad) continue;
                    float ciclo=_Time.y*ritmo*(0.6+0.8*r1)+r2*9; float vuelta=floor(ciclo);
                    float y=_Alto*1.08-bajada(frac(ciclo))*1.25*_Alto;
                    float cx=(c+0.5+(azar(float2(c,vuelta+semilla))-0.5)*0.6)*ancho;
                    float serpea=(sin(uv.y*23+c*3)+0.5*sin(uv.y*51+c))*ancho*0.07;
                    float dx=uv.x-cx-serpea; float dy=uv.y-y; float rad=ancho*(0.16+0.13*r2);
                    float forma=length(float2(dx,dy>0?dy*0.55:dy))/rad;
                    altura=max(altura,saturate(1-forma*forma));
                    if(dy>0){ float seca=saturate(1-dy*(1.6+r1)); float hilo=saturate(1-abs(dx)/(rad*0.42))*seca;
                        float cuenta=frac(uv.y/(ancho*0.55)+r1); float perla=saturate(1-length(float2(dx/(rad*0.5),(cuenta-0.5)*2.2)))*step(0.45,azar(float2(c,floor(uv.y/(ancho*0.55)+r1))));
                        altura=max(altura,max(hilo*0.35,perla*seca*0.8)); }
                }
                return altura;
            }
            float pegadas(float2 uv,float celda,float semilla)
            {
                float2 id=floor(uv/celda); float2 f=uv/celda-id-0.5; float r=azar(id+semilla); float2 d=f-(float2(azar(id+3.1+semilla),azar(id+7.7+semilla))-0.5)*0.55;
                float vida=frac(_Time.y*0.05*(0.5+r)+r*7); float radio=(0.08+0.2*r)*smoothstep(0,0.15,vida)*smoothstep(1,0.75,vida);
                return r<_Cantidad*0.75?saturate(1-dot(d,d)/max(1e-4,radio*radio)):0;
            }
            float agua(float2 uv){ return max(max(carril(uv,0.085,0.11,1.0),carril(uv+0.03,0.05,0.16,5.0)*0.8),max(pegadas(uv,0.035,2.0)*0.7,pegadas(uv+0.4,0.019,9.0)*0.5)); }
            fixed4 frag(v i):SV_Target
            {
                float asp=_MainTex_TexelSize.w/_MainTex_TexelSize.z; float2 uv=float2(i.uv.x,i.uv.y*asp);
                float h=agua(uv); float2 e=float2(0.0022,0);
                float2 n=float2(agua(uv+e.xy)-h,agua(uv+e.yx)-h);
                float foco=lerp(_Empanado*5.0,0,smoothstep(0.02,0.25,h));
                half3 col=tex2Dlod(_MainTex,float4(i.uv-n*0.045,0,foco)).rgb;
                col*=1+dot(n,float2(-0.5,0.9))*0.55;
                col+=pow(saturate(dot(n,float2(-0.6,0.8))*1.3),3)*0.35;
                col+=_Relampago*half3(0.55,0.65,0.95)*(0.25+col);
                return fixed4(col,1)*i.c;
            }
            ENDCG
        }
    }
}
