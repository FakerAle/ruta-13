using System;
using System.Collections;
using System.Globalization;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using UnityEngine;
using UnityEngine.Networking;

namespace Ruta13.Juego
{
    /// <summary>
    /// Cada version publicada se pide, como en Pixel Blox. En el iPhone es solo: se le pregunta a la App Store que version hay y se
    /// exige a las horas de publicada (tarda en llegar a todos los paises). En Android, y para exigir ya en cualquiera, se cambia
    /// <c>version.json</c> en la web del juego. Lo aprendido queda en el telefono: el modo avion no lo salta.
    /// Nunca corta un nivel: espera a que se salga del tablero.
    /// </summary>
    public sealed class Actualizar : MonoBehaviour
    {
        const string Web = "https://jams-technologies.com/ruta13/version.json", Apple = "https://itunes.apple.com/lookup"; const float CadaCuanto = 1800;
        const string KMinima = "r13.act.minima", KTienda = "r13.act.tienda", KFecha = "r13.act.fecha", KAuto = "r13.act.auto", KEspera = "r13.act.espera"; const string AppStore = "https://apps.apple.com/app/id6850026668", Play = "market://details?id=com.jamstechnologies.ruta13";
        /// La version que hay que instalar para seguir; null si esta al dia.
        public static string Exigida { get; private set; }
        float proxima; VentActualizar ventana;
        static bool Android => Application.platform == RuntimePlatform.Android;

        void Start() { Repasar(); if (Arranque.CarpetaDePrueba == null) StartCoroutine(Preguntar()); }
        void OnApplicationPause(bool fuera) { if (fuera) return; Repasar(); if (Arranque.CarpetaDePrueba == null && Time.realtimeSinceStartup >= proxima) StartCoroutine(Preguntar()); }

        public static void Repasar() => Exigida = Versiones.Exigida(Application.version, PlayerPrefs.GetString(KMinima, ""), PlayerPrefs.GetString(KTienda, ""), PlayerPrefs.GetString(KFecha, ""), PlayerPrefs.GetInt(KAuto, 1) == 1, PlayerPrefs.GetInt(KEspera, 6), DateTime.UtcNow);

        IEnumerator Preguntar()
        {
            proxima = Time.realtimeSinceStartup + CadaCuanto; yield return new WaitForSecondsRealtime(3);
            string r = null; yield return Pedir(Web + "?_=" + DateTimeOffset.UtcNow.ToUnixTimeSeconds(), x => r = x); var o = Leer(r);
            if (o != null) { PlayerPrefs.SetString(KMinima, Json.Texto(o, Android ? "minimo_android" : "minimo_ios", "") ?? ""); PlayerPrefs.SetInt(KAuto, Json.Booleano(o, "automatico", true) ? 1 : 0); PlayerPrefs.SetInt(KEspera, Json.Entero(o, "espera_horas", 6)); }
            if (!Android)
            {
                r = null; yield return Pedir(Apple + "?bundleId=" + Application.identifier + "&country=" + Pais() + "&_=" + DateTimeOffset.UtcNow.ToUnixTimeSeconds(), x => r = x); string v = Versiones.Campo(r, "version"); // vacio: en ese pais no se vende, se deja pasar
                if (v != null) { PlayerPrefs.SetString(KTienda, v); PlayerPrefs.SetString(KFecha, Versiones.Campo(r, "currentVersionReleaseDate") ?? ""); }
            }
            PlayerPrefs.Save(); Repasar();
        }
        static IEnumerator Pedir(string url, Action<string> al)
        {
            for (int i = 0; i < 2; i++) { using var q = UnityWebRequest.Get(url); q.timeout = 12; yield return q.SendWebRequest(); if (q.result == UnityWebRequest.Result.Success) { al(q.downloadHandler.text); yield break; } if (q.responseCode >= 400) yield break; yield return new WaitForSecondsRealtime(20); }
        }
        static System.Collections.Generic.Dictionary<string, object> Leer(string s) { try { return string.IsNullOrEmpty(s) ? null : Json.LeerObjeto(s); } catch (Exception) { return null; } }
        static string Pais() { try { string p = RegionInfo.CurrentRegion.TwoLetterISORegionName; if (p != null && p.Length == 2) return p.ToLowerInvariant(); } catch (Exception) { } return "us"; }

        void Update()
        {
            if (ventana) { if (Exigida == null) { ventana.Cerrar(); ventana = null; } return; } if (Exigida == null || !Arranque.Uno) return;
            var n = Arranque.Uno.Nav; if (!n || !n.Actual || n.Moviendo || n.HayModal || Arranque.Uno.Reiniciando || n.Actual is PantNivel) return; ventana = n.Abrir<VentActualizar>(Exigida);
        }
        public static void IrALaTienda() => Application.OpenURL(Android ? Play : AppStore);
    }

    /// Hay version nueva: no se cierra; solo se puede ir a la tienda.
    public sealed class VentActualizar : Modal
    {
        protected override Vector2 Tamano => new(960, 1120); protected override bool CierraFuera => false;
        protected override void Armar(object dato)
        {
            Titulo(T.De("actualizar.titulo"), -54); HaloUI.Crear(Cuerpo.transform, new Vector2(0, 130), 760, Paleta.A(Paleta.Farol, 0.45f), 0.08f); var i = Kit.Imagen(Cuerpo.transform, "Bus", Piezas.S("Bus_Ruta13"), Color.white); i.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 130, 460, 460); i.preserveAspect = true;
            var t = Kit.Texto(Cuerpo.transform, T.De("actualizar.texto", Application.version, (string)dato), 42, Paleta.Blanco, 700); t.Banda(0, 0, 232, 180, 70); t.enableAutoSizing = true; t.fontSizeMax = 42; t.fontSizeMin = 28;
            var b = Kit.Principal(Cuerpo.transform, T.De("actualizar.boton"), Actualizar.IrALaTienda, 56); b.Banda(0, 0, 56, 150, 110); b.gameObject.AddComponent<Respira>();
        }
        public override void Atras() => Opciones.AlFondo();
    }
}
