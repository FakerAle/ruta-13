using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Ruta13.Servicios
{
    public enum ResultadoDeNombre
    {
        Listo,
        Corto,
        Largo,
        /// <summary>Trae algo que no es letra, número, espacio, punto, guion ni apóstrofo.</summary>
        SignoRaro,
        NoPermitido,
        /// <summary>No alcanzan las monedas para cambiarlo: no se tocó nada.</summary>
        SinSaldo,
        NoGuardado
    }

    /// <summary>
    /// El nombre del ranking: de 3 a 14 caracteres, sin groserías en español, inglés ni portugués. Un servidor de verdad
    /// tiene que repetir esta revisión: lo que sale de un teléfono se puede cambiar por el camino.
    /// </summary>
    public static class Nombres
    {
        public const int Minimo = 3, Maximo = 14;

        // Palabras enteras: dentro de otra pueden ser inocentes (disputa, Vergara, Maricarmen, canal, Cassandra).
        static readonly HashSet<string> enteras = new HashSet<string>((
            "puta puto putas putos putita putito puton putona verga vergas marica maricas maricon maricona culo culos culito teta tetas polla pollas pene penes pito coño cono concha pija pijas joto jotos " +
            "perra perras zorra zorras picha chimbo mamon mamona mamaguevo mamahuevo idiota idiotas imbecil estupido estupida hp hpta sexo sexy violador negrata sudaca chucha chocha coger culiar culear ojete cagon cagada caca pedo pedos " +
            "ass asses arse tit tits cock cocks dick dicks cum cums sex rape rapist slut sluts hoe hoes fag fags anal anus penis vagina pussy damn crap piss nazi nazis kkk retard cunt cunts shit shits shitty twat wank wanker jerkoff homo " +
            "cu cus porra foda fodas rola rolas pau viado viados bicha bichas bosta merda merdas cacete piroca xota xoxota buceta puteiro otario babaca vadia vadias corno puta estuprador cuzao").Split(' '));

        // Raíces que no aparecen dentro de nombres normales: se buscan en cualquier parte, también con las letras separadas.
        static readonly string[] raices =
        {
            "hijueputa", "jueputa", "hijodeputa", "hijadeputa", "hdeputa", "malparid", "gonorre", "pendej", "mierda", "carechimba", "caremonda", "careverga", "carepicha", "pirobo", "mariconaz",
            "chingad", "chingar", "chupala", "chupamela", "mamaverga", "vergudo", "putamadre", "gilipolla", "cabron", "culero", "follar", "pajer", "pedofil", "paedo", "pedoph", "hitler", "violacion",
            "fuck", "fuk", "motherf", "bitch", "biatch", "asshole", "dickhead", "cocksuck", "nigger", "nigga", "faggot", "whore", "bullshit", "blowjob", "handjob", "porno", "pornh", "masturb",
            "caralho", "foder", "fodase", "fodid", "arrombad", "punhet", "filhadaputa", "filhodaputa", "vagabund", "desgracad", "estupr", "cuzao", "boquete"
        };

        /// <summary>Sin espacios a los lados ni repetidos, y sin caracteres invisibles.</summary>
        public static string Limpiar(string texto)
        {
            if (texto == null) return "";
            var b = new StringBuilder(texto.Length);
            foreach (char c in texto.Normalize(NormalizationForm.FormC))
            {
                UnicodeCategory u = char.GetUnicodeCategory(c);
                if (char.IsWhiteSpace(c))
                {
                    if (b.Length > 0 && b[b.Length - 1] != ' ') b.Append(' ');
                }
                else if (u != UnicodeCategory.Format && u != UnicodeCategory.Control) b.Append(c);
            }
            return b.ToString().Trim();
        }

        /// <param name="limpio">Como se guardaría. Sirve para dejarlo así en la caja.</param>
        public static ResultadoDeNombre Revisar(string texto, out string limpio)
        {
            limpio = Limpiar(texto);
            if (limpio.Length < Minimo) return ResultadoDeNombre.Corto;
            if (limpio.Length > Maximo) return ResultadoDeNombre.Largo;
            bool letra = false;
            foreach (char c in limpio)
            {
                bool esLetra = char.IsLetter(c) && c < 'ɐ'; // latinas: las que tiene la letra del juego
                letra |= esLetra;
                if (!esLetra && !(c >= '0' && c <= '9') && " .-_'".IndexOf(c) < 0) return ResultadoDeNombre.SignoRaro;
            }
            if (!letra) return ResultadoDeNombre.SignoRaro;
            return TieneGroseria(limpio) ? ResultadoDeNombre.NoPermitido : ResultadoDeNombre.Listo;
        }

        static bool TieneGroseria(string nombre)
        {
            // El 1 hace de «i» y de «l»: se prueban las dos lecturas.
            foreach (char uno in new[] { 'i', 'l' })
            {
                var palabras = new List<string>();
                var suelta = new StringBuilder(); // «p u t a», «p.u.t.a»
                foreach (string p in Plano(nombre, uno).Split(' '))
                {
                    if (p.Length == 1) { suelta.Append(p); continue; }
                    if (suelta.Length > 0) palabras.Add(suelta.ToString());
                    suelta.Clear();
                    if (p.Length > 0) palabras.Add(p);
                }
                if (suelta.Length > 0) palabras.Add(suelta.ToString());
                foreach (string p in palabras)
                    if (enteras.Contains(p) || enteras.Contains(SinRepetidas(p)) || enteras.Contains(p.TrimEnd('0', '1', '2', '3', '4', '5', '6', '7', '8', '9'))) return true;
                string todo = string.Concat(palabras), corto = SinRepetidas(todo);
                if (enteras.Contains(todo)) return true;
                foreach (string r in raices)
                    if (todo.Contains(r) || corto.Contains(SinRepetidas(r))) return true;
            }
            return false;
        }

        /// <summary>Minúsculas sin tildes, con los números que hacen de letra cambiados y lo demás como espacio. Los números del final se quedan.</summary>
        static string Plano(string t, char uno)
        {
            var b = new StringBuilder(t.Length);
            foreach (char c in t.ToLowerInvariant().Normalize(NormalizationForm.FormD))
            {
                if (char.GetUnicodeCategory(c) == UnicodeCategory.NonSpacingMark) continue;
                b.Append(char.IsLetterOrDigit(c) ? c : ' ');
            }
            for (int i = b.Length - 1, hayLetra = 0; i >= 0; i--)
            {
                char c = b[i];
                if (c == ' ') hayLetra = 0;
                else if (!char.IsDigit(c)) hayLetra = 1;
                else if (hayLetra == 1 || i > 0 && char.IsLetter(b[i - 1])) // «put0» sí, «Bus 13» no
                {
                    int k = "013457".IndexOf(c);
                    if (k >= 0) b[i] = "oieast"[k];
                    if (c == '1') b[i] = uno;
                }
            }
            return b.ToString();
        }

        static string SinRepetidas(string t)
        {
            var b = new StringBuilder(t.Length);
            foreach (char c in t)
                if (b.Length == 0 || b[b.Length - 1] != c) b.Append(c);
            return b.ToString();
        }
    }
}
