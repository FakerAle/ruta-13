using UnityEngine;

namespace Ruta13.Juego
{
    /// Camara ortografica cenital con cizalla: el suelo (y = 0) se ve sin deformar y cada metro de altura
    /// sube `Alza` metros en pantalla. Se ven a la vez el techo y la fachada sur de las cosas.
    [RequireComponent(typeof(Camera))]
    public sealed class CamaraOblicua : MonoBehaviour
    {
        public const float Alza = 0.62f;
        const float Altura = 12f;
        Camera cam;
        public Camera Cam => cam ? cam : cam = GetComponent<Camera>();
        /// Medio alto de la vista en metros y punto del suelo en el centro de la pantalla.
        public float MedioAlto = 5f;
        public Vector2 Centro;
        public Vector2 Temblor;

        void OnEnable() { Cam.orthographic = true; }
        void OnDisable() { Cam.ResetProjectionMatrix(); Cam.ResetCullingMatrix(); Shader.SetGlobalVector("_R13_Vista", Vector4.zero); }

        void LateUpdate() => Aplicar();

        public void Aplicar()
        {
            var t = transform;
            t.position = new Vector3(Centro.x + Temblor.x, Altura, Centro.y + Temblor.y);
            t.rotation = Quaternion.LookRotation(Vector3.down, Vector3.forward);
            Cam.orthographicSize = MedioAlto;
            float w = MedioAlto * Cam.aspect;
            var p = Matrix4x4.Ortho(-w, w, -MedioAlto, MedioAlto, 0.1f, 30f);
            // En vista, z = -(Altura - y): sumar Alza * y = Alza * (z + Altura) a la vertical.
            var s = Matrix4x4.identity;
            s.m12 = Alza; s.m13 = Alza * Altura;
            Cam.projectionMatrix = p * s;
            Cam.cullingMatrix = Cam.projectionMatrix * Cam.worldToCameraMatrix;
            Shader.SetGlobalVector("_R13_Vista", new Vector4(0, 1, -Alza, 1));
        }

        /// Punto del mundo a la altura `y` que queda bajo un punto de la pantalla.
        public Vector3 Suelo(Vector2 pantalla, float y = 0)
        {
            var v = new Vector2(pantalla.x / Cam.pixelWidth * 2 - 1, pantalla.y / Cam.pixelHeight * 2 - 1);
            return new Vector3(Centro.x + v.x * MedioAlto * Cam.aspect, y, Centro.y + v.y * MedioAlto - Alza * y);
        }

        public Vector2 EnPantalla(Vector3 p)
        {
            float x = (p.x - Centro.x) / (MedioAlto * Cam.aspect), y = (p.z + Alza * p.y - Centro.y) / MedioAlto;
            return new Vector2((x + 1) * 0.5f * Cam.pixelWidth, (y + 1) * 0.5f * Cam.pixelHeight);
        }
    }
}
