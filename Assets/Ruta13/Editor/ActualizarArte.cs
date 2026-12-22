using System.Collections.Generic;
using System.IO;
using System.Linq;
using Ruta13.Juego;
using UnityEditor;
using UnityEngine;

namespace Ruta13.Editor
{
    /// Ruta 13 > Actualizar arte: crea los materiales de materiales.json, los enlaza a los FBX por nombre
    /// y llena el catalogo con modelos, laminas, iconos y sonidos.
    public static class ActualizarArte
    {
        const string Arte = "Assets/Ruta13/Art";
        public const string Catalogo = "Assets/Ruta13/Resources/CatalogoArte.asset";

        [MenuItem("Ruta 13/Actualizar arte")]
        public static void Todo()
        {
            AssetDatabase.Refresh();
            Texturas();
            var mats = Materiales();
            Modelos(mats);
            Llenar(mats);
            AssetDatabase.SaveAssets();
        }

        static IEnumerable<string> Archivos(string sub, string ext) =>
            Directory.Exists($"{Arte}/{sub}") ? Directory.GetFiles($"{Arte}/{sub}", "*" + ext, SearchOption.AllDirectories).Select(p => p.Replace('\\', '/')).OrderBy(p => p) : Enumerable.Empty<string>();

        static void Texturas()
        {
            foreach (var p in Archivos("Texturas", ".png"))
            {
                var t = (TextureImporter)AssetImporter.GetAtPath(p); if (t == null) continue;
                bool normal = Path.GetFileNameWithoutExtension(p).EndsWith("_N"); bool cambia = false;
                var tipo = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
                if (t.textureType != tipo) { t.textureType = tipo; cambia = true; }
                if (t.anisoLevel != 4) { t.anisoLevel = 4; cambia = true; }
                if (t.maxTextureSize != 1024) { t.maxTextureSize = 1024; cambia = true; }
                if (Movil(t, normal ? TextureImporterFormat.ASTC_5x5 : TextureImporterFormat.ASTC_6x6, 1024) | cambia) t.SaveAndReimport();
            }
            foreach (var p in Archivos("Laminas", ".png").Concat(Archivos("Laminas", ".jpg")))
            {
                var t = (TextureImporter)AssetImporter.GetAtPath(p); if (t == null) continue; bool cambia = false;
                bool mip = Path.GetFileNameWithoutExtension(p) == "Radio_Fondo"; // con mipmaps solo se comprime si mide potencia de dos (si no, pesa 18 MB)
                var escala = mip ? TextureImporterNPOTScale.ToNearest : TextureImporterNPOTScale.None; if (t.npotScale != escala) { t.npotScale = escala; cambia = true; }
                if (t.wrapMode != TextureWrapMode.Clamp) { t.wrapMode = TextureWrapMode.Clamp; cambia = true; }
                if (!t.alphaIsTransparency && t.DoesSourceTextureHaveAlpha()) { t.alphaIsTransparency = true; cambia = true; }
                if (t.mipmapEnabled != mip) { t.mipmapEnabled = mip; cambia = true; }
                if (t.maxTextureSize != 4096) { t.maxTextureSize = 4096; cambia = true; }
                if (Movil(t, TextureImporterFormat.ASTC_5x5, 4096) | cambia) t.SaveAndReimport();
            }
            foreach (var p in Archivos("Iconos", ".png"))
            {
                var t = (TextureImporter)AssetImporter.GetAtPath(p); if (t == null) continue; bool cambia = false;
                if (t.textureType != TextureImporterType.Sprite) { t.textureType = TextureImporterType.Sprite; t.spriteImportMode = SpriteImportMode.Single; cambia = true; }
                if (!t.mipmapEnabled) { t.mipmapEnabled = true; cambia = true; }
                if (!t.alphaIsTransparency) { t.alphaIsTransparency = true; cambia = true; }
                if (Movil(t, TextureImporterFormat.ASTC_5x5, 1024) | cambia) t.SaveAndReimport();
            }
        }

        static bool Movil(TextureImporter t, TextureImporterFormat f, int max)
        {
            bool c = false;
            foreach (var pl in new[] { "iPhone", "Android" })
            {
                var s = t.GetPlatformTextureSettings(pl);
                if (s.overridden && s.format == f && s.maxTextureSize == max) continue;
                s.overridden = true; s.format = f; s.maxTextureSize = max; t.SetPlatformTextureSettings(s); c = true;
            }
            return c;
        }

        static Color Hex(string h) => ColorUtility.TryParseHtmlString(h, out var c) ? c : Color.magenta;

        static Dictionary<string, Material> Materiales()
        {
            var salida = new Dictionary<string, Material>();
            string json = $"{Arte}/materiales.json";
            if (!File.Exists(json)) { Debug.LogWarning("[Ruta 13] Aun no hay materiales.json"); return salida; }
            Directory.CreateDirectory($"{Arte}/Materiales");
            var raiz = (Dictionary<string, object>)MiniJson.Leer(File.ReadAllText(json));
            var sup = Shader.Find("Ruta13/Superficie"); var agua = Shader.Find("Ruta13/Agua");
            foreach (var kv in raiz)
            {
                if (kv.Value is not Dictionary<string, object> f) continue;
                string n = kv.Key, ruta = $"{Arte}/Materiales/{n}.mat";
                bool esAgua = n is "M_Agua" or "M_Cascada";
                var m = AssetDatabase.LoadAssetAtPath<Material>(ruta);
                if (m == null) { m = new Material(esAgua ? agua : sup); AssetDatabase.CreateAsset(m, ruta); }
                m.shader = esAgua ? agua : sup;
                salida[n] = m;
                string S(string k, string d = "") => f.TryGetValue(k, out var v) && v is string s ? s : d;
                float N(string k, float d = 0) => f.TryGetValue(k, out var v) && v is double x ? (float)x : d;
                if (esAgua)
                {
                    bool cas = n == "M_Cascada";
                    m.SetFloat("_UvModelo", cas ? 1 : 0); if (cas) m.EnableKeyword("_UV_MODELO"); else m.DisableKeyword("_UV_MODELO");
                    m.SetVector("_Corriente", cas ? new Vector4(0.02f, -0.9f, 5, 1.6f) : new Vector4(0.3f, 0.02f, 3.2f, 7f));
                    m.SetFloat("_Cantidad", cas ? 0.62f : 0.34f);
                    EditorUtility.SetDirty(m); continue;
                }
                var col = Hex(S("color", "#FFFFFF")); col.a = N("alfa", 1);
                m.SetColor("_BaseColor", col);
                m.SetColor("_TonoA", Hex(S("tonoA", "#FFFFFF"))); m.SetColor("_TonoB", Hex(S("tonoB", "#FFFFFF"))); m.SetFloat("_TonoEscala", N("tonoEscala", 1)); m.SetFloat("_Metal", N("metal")); m.SetFloat("_Brillo", N("brillo", 0.3f));
                m.SetColor("_Emision", Hex(S("emision", "#000000")).linear * N("fuerza"));
                Texture2D Tex(string a) => string.IsNullOrEmpty(a) ? null : AssetDatabase.LoadAssetAtPath<Texture2D>($"{Arte}/Texturas/{a}");
                m.SetTexture("_BaseMap", Tex(S("textura"))); m.SetTexture("_NormalMap", Tex(S("normal"))); m.SetTexture("_EmisionMap", Tex(S("texturaEmision")));
                bool B(string k, bool d = false) => f.TryGetValue(k, out var v) ? v is bool b ? b : v is double q && q > 0.5 : d; m.SetFloat("_NormalFuerza", N("relieve", 1)); m.SetFloat("_BrilloAlfa", B("brilloEnAlfa") ? 1 : 0); m.SetFloat("_AlfaVertice", B("alfaVertice") ? 1 : 0);
                m.SetVector("_Corre", f.TryGetValue("uvCorre", out var co) && co is List<object> cl && cl.Count == 2 ? new Vector4(System.Convert.ToSingle(cl[0]), System.Convert.ToSingle(cl[1]), 0, 0) : Vector4.zero);
                if (f.TryGetValue("mosaico", out var mo) && mo is List<object> l && l.Count == 2) m.SetTextureScale("_BaseMap", new Vector2(System.Convert.ToSingle(l[0]), System.Convert.ToSingle(l[1])));
                bool mundo = N("uv_mundo") > 0.5f || (f.TryGetValue("uv_mundo", out var um) && um is bool ub && ub);
                m.SetFloat("_UvMundo", mundo ? 1 : 0); if (mundo) m.EnableKeyword("_UV_MUNDO"); else m.DisableKeyword("_UV_MUNDO");
                m.SetFloat("_Viento", N("viento", n.Contains("Hoja") || n.Contains("Palma") && !n.Contains("Tronco") ? 0.6f : 0));
                m.SetFloat("_Corte", N("corte"));
                m.SetFloat("_Caras", B("dosCaras", n.Contains("Hoja")) ? 0 : 2);
                bool trans = col.a < 0.99f || B("transparente");
                m.SetFloat("_Src", trans ? 5 : 1); m.SetFloat("_Dst", trans ? 10 : 0); m.SetFloat("_ZW", trans ? 0 : 1);
                m.renderQueue = trans ? 3000 : -1;
                m.enableInstancing = true;
                EditorUtility.SetDirty(m);
            }
            AssetDatabase.SaveAssets();
            return salida;
        }

        static void Modelos(Dictionary<string, Material> mats)
        {
            foreach (var p in Archivos("Modelos", ".fbx"))
            {
                var i = (ModelImporter)AssetImporter.GetAtPath(p); if (i == null) continue; bool cambia = false;
                if (i.importAnimation || i.animationType != ModelImporterAnimationType.None) { i.importAnimation = false; i.animationType = ModelImporterAnimationType.None; cambia = true; }
                if (i.importCameras || i.importLights) { i.importCameras = i.importLights = false; cambia = true; }
                if (i.materialImportMode != ModelImporterMaterialImportMode.ImportStandard) { i.materialImportMode = ModelImporterMaterialImportMode.ImportStandard; cambia = true; }
                if (!i.isReadable) { i.isReadable = true; cambia = true; } // Juntar.cs une mallas en el telefono
                if (i.importTangents != ModelImporterTangents.CalculateMikk) { i.importTangents = ModelImporterTangents.CalculateMikk; cambia = true; }
                var mapa = i.GetExternalObjectMap();
                foreach (var kv in mats)
                {
                    var id = new AssetImporter.SourceAssetIdentifier(typeof(Material), kv.Key);
                    if (mapa.TryGetValue(id, out var ya) && ya == kv.Value) continue;
                    i.AddRemap(id, kv.Value); cambia = true;
                }
                if (cambia) i.SaveAndReimport();
            }
        }

        /// Banco de sonido e importacion: musica en memoria comprimida y a 48 kHz; efectos listos para sonar al instante.
        static Ruta13.Sonido.BancoDeSonido Banco()
        {
            const string ruta = "Assets/Ruta13/Audio/BancoDeSonido.asset"; var b = AssetDatabase.LoadAssetAtPath<Ruta13.Sonido.BancoDeSonido>(ruta); if (b == null) { b = ScriptableObject.CreateInstance<Ruta13.Sonido.BancoDeSonido>(); AssetDatabase.CreateAsset(b, ruta); }
            foreach (var (campo, archivo) in Ruta13.Sonido.BancoDeSonido.Archivos)
            {
                string p = "Assets/Ruta13/Audio/" + archivo + ".wav"; if (AssetImporter.GetAtPath(p) is not AudioImporter i) { Debug.LogWarning("[Ruta 13] Falta el audio " + p); continue; }
                bool musica = archivo[0] == '0', bucle = archivo.EndsWith("_8s"); var q = i.defaultSampleSettings; var pide = q; pide.loadType = musica ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; pide.compressionFormat = musica || bucle ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; pide.quality = 0.72f; pide.sampleRateSetting = AudioSampleRateSetting.PreserveSampleRate; pide.preloadAudioData = true;
                if (!q.Equals(pide) || i.loadInBackground) { i.defaultSampleSettings = pide; i.loadInBackground = false; i.SaveAndReimport(); }
                typeof(Ruta13.Sonido.BancoDeSonido).GetField(campo).SetValue(b, AssetDatabase.LoadAssetAtPath<AudioClip>(p));
            }
            EditorUtility.SetDirty(b); return b;
        }

        static void Llenar(Dictionary<string, Material> mats)
        {
            Directory.CreateDirectory("Assets/Ruta13/Resources");
            var c = AssetDatabase.LoadAssetAtPath<CatalogoArte>(Catalogo);
            if (c == null) { c = ScriptableObject.CreateInstance<CatalogoArte>(); AssetDatabase.CreateAsset(c, Catalogo); }
            c.modelos = Archivos("Modelos", ".fbx").Select(AssetDatabase.LoadAssetAtPath<GameObject>).Where(x => x).ToList();
            c.laminas = Archivos("Laminas", ".png").Concat(Archivos("Laminas", ".jpg")).Select(AssetDatabase.LoadAssetAtPath<Texture2D>).Where(x => x).ToList();
            c.iconos = Archivos("Iconos", ".png").Select(AssetDatabase.LoadAssetAtPath<Sprite>).Where(x => x).ToList();
            c.materiales = mats.Values.ToList(); c.sonidos = Banco();
            EditorUtility.SetDirty(c);
            Debug.Log($"[Ruta 13] Arte: {c.modelos.Count} modelos, {c.laminas.Count} laminas, {c.iconos.Count} iconos, {c.materiales.Count} materiales.");
            foreach (var g in c.modelos)
                foreach (var r in g.GetComponentsInChildren<Renderer>(true))
                    foreach (var m in r.sharedMaterials)
                        if (m == null || !mats.ContainsValue(m)) Debug.LogWarning($"[Ruta 13] {g.name}/{r.name}: material sin ficha ({(m ? m.name : "nulo")})");
        }
    }

    /// Lector JSON minimo para el editor (objetos, listas, textos, numeros, booleanos).
    static class MiniJson
    {
        public static object Leer(string s) { int i = 0; return Valor(s, ref i); }
        static void Salta(string s, ref int i) { while (i < s.Length && char.IsWhiteSpace(s[i])) i++; }
        static object Valor(string s, ref int i)
        {
            Salta(s, ref i);
            switch (s[i])
            {
                case '{':
                    { var d = new Dictionary<string, object>(); i++; Salta(s, ref i);
                      while (s[i] != '}') { Salta(s, ref i); var k = Texto(s, ref i); Salta(s, ref i); i++; d[k] = Valor(s, ref i); Salta(s, ref i); if (s[i] == ',') i++; Salta(s, ref i); }
                      i++; return d; }
                case '[':
                    { var l = new List<object>(); i++; Salta(s, ref i);
                      while (s[i] != ']') { l.Add(Valor(s, ref i)); Salta(s, ref i); if (s[i] == ',') i++; Salta(s, ref i); }
                      i++; return l; }
                case '"': return Texto(s, ref i);
                case 't': i += 4; return true;
                case 'f': i += 5; return false;
                case 'n': i += 4; return null;
                default:
                    { int j = i; while (i < s.Length && "+-0123456789.eE".IndexOf(s[i]) >= 0) i++; return double.Parse(s.Substring(j, i - j), System.Globalization.CultureInfo.InvariantCulture); }
            }
        }
        static string Texto(string s, ref int i)
        {
            var b = new System.Text.StringBuilder(); i++;
            while (s[i] != '"')
            {
                if (s[i] == '\\') { i++; if (s[i] == 'u') { b.Append((char)System.Convert.ToInt32(s.Substring(i + 1, 4), 16)); i += 4; } else b.Append(s[i] switch { 'n' => '\n', 't' => '\t', var c => c }); }
                else b.Append(s[i]);
                i++;
            }
            i++; return b.ToString();
        }
    }
}
