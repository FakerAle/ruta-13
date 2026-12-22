// Generador de tableros de Ruta 13: camino, piezas, buscador de soluciones y medidor de dificultad.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <map>
#include <random>
#include <set>
#include <string>
#include <vector>
using namespace std;
typedef mt19937_64 Azar;

// Direcciones N E S O = 0..3; bit 1<<d.
static const int DX[4] = {0, 1, 0, -1}, DY[4] = {-1, 0, 1, 0};
static inline int op(int d) { return (d + 2) & 3; }
static inline int girar(int m, int k) { k &= 3; return ((m << k) | (m >> (4 - k))) & 15; }
static inline bool recta(int m) { return m == 5 || m == 10; }
static inline bool codo(int m) { return m == 3 || m == 6 || m == 12 || m == 9; }

enum Tipo : char { TERRENO = '.', RIO = '~', FIJA = 'f', MOVIL = 'm', PUENTE = 'p', CRUCE = 'x', GLORIETA = 'g', CASITA = 'c', PUNTA = 's', FRAGIL = 'r', SUELTA = 'd', HUECO = 'h', DOBLE = 'b', AGUJERO = 'o' };
// AGUJERO: hoyo negro, en parejas. Tiene una sola boca; se entra por uno y se sale por el otro (Mapa::par).
// DOBLE: dos curvas en la misma losa (la mascara y su complemento). El viaje pasa dos veces; solo tiene dos posiciones y las dos encajan con las vecinas.

struct Mapa {
    int W, H; vector<int> camino; vector<char> tipo; vector<int> fin; // mascara resuelta por celda
    vector<int> paradas; int salida, meta; vector<int> par; // par[c]: el otro hoyo, o -1
    int pareja(int c) const { return par.empty() ? -1 : par[c]; }
    int vec(int c, int d) const { int x = c % W + DX[d], y = c / W + DY[d]; return x < 0 || y < 0 || x >= W || y >= H ? -1 : y * W + x; }
    int dirDe(int a, int b) const { for (int d = 0; d < 4; d++) if (vec(a, d) == b) return d; return -1; }
    int n() const { return W * H; }
    bool flexible(int c) const { return tipo[c] == GLORIETA || tipo[c] == CASITA; }
    bool movil(int c) const { return tipo[c] == MOVIL || tipo[c] == FRAGIL || tipo[c] == SUELTA || tipo[c] == DOBLE; }
    bool dosGiros(int c) const { return tipo[c] == DOBLE || recta(fin[c]); } // a la segunda vuelta queda igual
    bool via(int c) const { return tipo[c] != TERRENO && tipo[c] != RIO && tipo[c] != HUECO; }
};

// ------------------------------------------------------------------ camino
struct Camino {
    int W, H; vector<int> P; vector<int> uso; vector<int> par; vector<char> rio; int cruces = 0; Azar& az;
    Camino(int w, int h, Azar& a) : W(w), H(h), uso(w * h, 0), par(w * h, -1), rio(h, 0), az(a) {}
    int R(int a, int b) { return a + (int)(az() % (uint64_t)(b - a + 1)); }
    int vec(int c, int d) const { int x = c % W + DX[d], y = c / W + DY[d]; return x < 0 || y < 0 || x >= W || y >= H ? -1 : y * W + x; }
    int dirDe(int a, int b) const { for (int d = 0; d < 4; d++) if (vec(a, d) == b) return d; return -1; }
    bool enRio(int c) const { return rio[c / W]; }
    bool libre(int c) const { return c >= 0 && uso[c] == 0 && !enRio(c); }

    /// Dijkstra con pesos al azar, sin pisar lo ocupado: un primer camino que ya serpentea.
    bool tramo(int S, int M, const vector<char>& no, vector<int>& sale) {
        int N = W * H; vector<double> peso(N), dist(N, 1e18); vector<int> de(N, -1); for (auto& p : peso) p = 0.2 + (az() % 1000) / 250.0;
        set<pair<double, int>> q; dist[S] = 0; q.insert({0, S});
        while (!q.empty()) {
            auto [d, c] = *q.begin(); q.erase(q.begin()); if (c == M) break;
            for (int k = 0; k < 4; k++) {
                int v = vec(c, k); if (v < 0 || (no[v] && v != M)) continue; if ((enRio(c) || enRio(v)) && (k == 1 || k == 3)) continue; // el rio solo se cruza de frente
                double e = d + peso[v]; if (e < dist[v]) { q.erase({dist[v], v}); dist[v] = e; de[v] = c; q.insert({e, v}); }
            }
        }
        if (de[M] < 0) return false; sale.clear(); for (int c = M; c >= 0; c = de[c]) sale.push_back(c); reverse(sale.begin(), sale.end()); return true;
    }
    bool inicial(int S, int M, int hoyos = 0) {
        int N = W * H; vector<char> no(N, 0); vector<int> p; P.clear(); no[S] = no[M] = 1; vector<pair<int, int>> hs; // primero los sitios de los hoyos: dentro, lejos entre si y fuera del rio
        for (int i = 0; i < hoyos; i++) { bool ok = false; for (int t = 0; t < 60 && !ok; t++) { int a = R(0, N - 1), b = R(0, N - 1); if (no[a] || no[b] || enRio(a) || enRio(b)) continue; int dx = abs(a % W - b % W), dy = abs(a / W - b / W); if (dx + dy < max(3, (W + H) / 3)) continue; bool junto = false; for (int c : {a, b}) for (int d = 0; d < 4; d++) { int v = vec(c, d); if (v >= 0 && no[v]) junto = true; } if (junto) continue; no[a] = no[b] = 1; hs.push_back({a, b}); ok = true; } if (!ok) return false; }
        int desde = S; for (int i = 0; i <= hoyos; i++) { int hasta = i < hoyos ? hs[i].first : M; if (!tramo(desde, hasta, no, p)) return false; for (int c : p) { P.push_back(c); no[c] = 1; } if (i < hoyos) { desde = hs[i].second; par[hs[i].first] = hs[i].second; par[hs[i].second] = hs[i].first; } }
        fill(uso.begin(), uso.end(), 0); for (int c : P) uso[c]++; return true;
    }
    void poner(size_t i, initializer_list<int> l) { P.insert(P.begin() + i, l); for (int c : l) uso[c]++; }

    bool bulto(int i) { // a-b pasa a a-a'-b'-b
        int a = P[i], b = P[i + 1]; if (enRio(a) || enRio(b)) return false; int d = dirDe(a, b); if (d < 0 || par[a] == b) return false; int k = (az() & 1) ? (d + 1) & 3 : (d + 3) & 3;
        for (int t = 0; t < 2; t++, k = op(k)) {
            int a1 = vec(a, k), b1 = vec(b, k); if (uso[a] > 1 || uso[b] > 1) return false; // un cruce no puede doblar
            if (libre(a1) && libre(b1)) { poner(i + 1, {a1, b1}); return true; }
        } return false;
    }
    bool esquina(int i) { // pasa la esquina al otro lado
        int a = P[i - 1], b = P[i], c = P[i + 1]; int d1 = dirDe(a, b), d2 = dirDe(b, c); if (par[b] >= 0 || d1 < 0 || d2 < 0) return false; if (d1 == d2 || uso[b] > 1 || uso[a] > 1 || uso[c] > 1 || enRio(a) || enRio(b) || enRio(c)) return false;
        int d = vec(a, d2); if (!libre(d)) return false; uso[b]--; uso[d]++; P[i] = d; return true;
    }
    bool saltoRio(int i) { // va y vuelve por el rio
        int a = P[i], b = P[i + 1]; int d = dirDe(a, b); if (d < 0 || par[a] == b || d == 0 || d == 2 || uso[a] > 1 || uso[b] > 1) return false;
        for (int k = 0; k <= 2; k += 2) { int a1 = vec(a, k), b1 = vec(b, k); if (a1 < 0 || b1 < 0 || !enRio(a1) || uso[a1] || uso[b1]) continue; int a2 = vec(a1, k), b2 = vec(b1, k); if (!libre(a2) || !libre(b2)) continue; poner(i + 1, {a1, a2, b2, b1}); return true; } return false;
    }
    bool rizo(int i) { // una vuelta que cruza su propia carretera
        if (i + 2 >= (int)P.size() || i < 1) return false; int p = P[i - 1], s = P[i], n = P[i + 1], x = P[i + 2]; int d = dirDe(p, s); if (d < 0 || par[s] >= 0 || par[n] >= 0 || par[x] >= 0) return false; if (dirDe(s, n) != d || uso[s] > 1 || uso[n] > 1 || enRio(s) || enRio(n) || enRio(x) || enRio(p)) return false;
        int q = dirDe(n, x); if (q == d || q == op(d) || uso[x] > 1 || i + 2 == (int)P.size() - 1) return false; int e1 = vec(n, op(q)), e2 = vec(s, op(q)), w = vec(s, q); if (!libre(e1) || !libre(e2) || !libre(w)) return false;
        poner(i + 2, {e1, e2, s, w}); cruces++; return true;
    }
    bool dobleCruce(int i) {
        int a = P[i], b = P[i + 1]; int d = dirDe(a, b); if (d < 0 || par[a] == b || uso[a] > 1 || uso[b] > 1 || enRio(a) || enRio(b)) return false;
        for (int t = 1; t <= 3; t += 2) {
            int k = (d + t) & 3; int s1 = vec(a, k), s2 = vec(b, k); if (s1 < 0 || s2 < 0 || uso[s1] != 1 || uso[s2] != 1) continue; int e1 = vec(s1, k), e2 = vec(s2, k); if (!libre(e1) || !libre(e2)) continue;
            if (!rectaEn(s1, d) || !rectaEn(s2, d)) continue; poner(i + 1, {s1, e1, e2, s2}); cruces += 2; return true;
        } return false;
    }
    bool rectaEn(int c, int d) const { for (size_t j = 1; j + 1 < P.size(); j++) if (P[j] == c && par[c] < 0) { int a = dirDe(P[j - 1], c), b = dirDe(c, P[j + 1]); return a == b && (a == d || a == op(d)); } return false; }
    /// Un cruce pasa a ser dos curvas: se recorre al reves la vuelta que cerraba y el viaje sigue siendo uno solo.
    void doblar(int x) { int i = -1, j = -1; for (int k = 0; k < (int)P.size(); k++) if (P[k] == x) { if (i < 0) i = k; else j = k; } reverse(P.begin() + i + 1, P.begin() + j); cruces--; }
    int usadas() const { int u = 0; for (int x : uso) u += x > 0; return u; }

    /// Alarga el camino hasta ocupar `meta` celdas con `quiereCruces` cruces.
    bool crecer(int objetivo, int quiereCruces) {
        int sin = 0; while (sin < 900) {
            int L = P.size(); int i = R(0, L - 2); bool ok = false; int que = R(0, 99);
            if (cruces < quiereCruces && que < 6) ok = rizo(i); else if (cruces < quiereCruces && que < 34) ok = dobleCruce(i); else if (que < 52) ok = saltoRio(i); else if (que < 70 && i > 0) { esquina(i); } else if (usadas() < objetivo) ok = bulto(i);
            sin = ok ? 0 : sin + 1; if (usadas() >= objetivo && cruces >= quiereCruces) break;
        } return usadas() >= objetivo * 92 / 100 && cruces >= quiereCruces;
    }
};

// ------------------------------------------------------------------ buscador: aristas entre celdas
struct Aristas {
    const Mapa& m; int N; vector<array<int, 4>> id; int E = 0, EA = 0; vector<signed char> v; // -1 sin saber
    vector<pair<int, int>> ext; vector<int> dirA; // celdas de cada arista y direccion desde la primera
    vector<int> hebra, vdob; int nh = 0; // hebras: un cruce tiene dos y una doble cuatro puntas; vdob = variable de cada doble (0: N con E, 1: N con O)
    vector<char> tipo; vector<int> masc; // puede sobreescribirse (losas sueltas)
    Aristas(const Mapa& mm, const vector<char>* t = nullptr, const vector<int>* k = nullptr) : m(mm), N(mm.n()), id(mm.n()), tipo(t ? *t : mm.tipo), masc(k ? *k : mm.fin) {
        for (auto& a : id) a = {-1, -1, -1, -1};
        for (int c = 0; c < N; c++) if (via(c)) for (int d = 1; d <= 2; d++) { int b = m.vec(c, d); if (b >= 0 && via(b)) { id[c][d] = id[b][op(d)] = E++; ext.push_back({c, b}); dirA.push_back(d); } }
        vdob.assign(N, -1); EA = E; for (int c = 0; c < N; c++) if (tipo[c] == DOBLE) { vdob[c] = E++; ext.push_back({c, c}); dirA.push_back(0); }
        v.assign(E, -1); hebra.assign(N, -1); for (int c = 0; c < N; c++) if (via(c)) { hebra[c] = nh; nh += tipo[c] == CRUCE ? 2 : tipo[c] == DOBLE ? 4 : 1; }
    }
    bool via(int c) const { return tipo[c] != TERRENO && tipo[c] != RIO && tipo[c] != HUECO; }
    int val(int c, int d) const { return id[c][d] < 0 ? 0 : v[id[c][d]]; }
    int heb(int c, int d) const { return tipo[c] == DOBLE ? hebra[c] + d : tipo[c] == CRUCE && (d == 1 || d == 3) ? hebra[c] + 1 : hebra[c]; }

    /// Lo que la celda sola obliga. Devuelve false si se contradice; junta en `sale` las aristas nuevas.
    bool local(int c, vector<pair<int, int>>& sale) const {
        char t = tipo[c]; int x[4]; for (int d = 0; d < 4; d++) x[d] = val(c, d); auto pon = [&](int d, int w) { if (x[d] == w) return true; if (x[d] != -1) return false; x[d] = w; sale.push_back({id[c][d], w}); return true; };
        if (t == FIJA || t == PUENTE || t == PUNTA || t == CRUCE || t == DOBLE || t == AGUJERO) { int k = t == CRUCE || t == DOBLE ? 15 : masc[c]; for (int d = 0; d < 4; d++) if (!pon(d, k >> d & 1)) return false; return true; }
        if (t == GLORIETA || t == CASITA) { int s = 0, u = 0; for (int d = 0; d < 4; d++) { s += x[d] == 1; u += x[d] == -1; } if (s > 2 || s + u < 2) return false; if (u && (s == 2 || s + u == 2)) for (int d = 0; d < 4; d++) if (x[d] == -1 && !pon(d, s == 2 ? 0 : 1)) return false; return true; }
        bool r = recta(masc[c]); for (int vuelta = 0; vuelta < 2; vuelta++) {
            for (int d = 0; d < 2; d++) { int a = x[d], b = x[d + 2]; if (a >= 0 && b >= 0) { if ((a == b) != r) return false; } else if (a >= 0) { if (!pon(d + 2, r ? a : 1 - a)) return false; } else if (b >= 0 && !pon(d, r ? b : 1 - b)) return false; }
            if (r) { for (int d = 0; d < 4; d++) if (x[d] >= 0) for (int e = 1; e <= 3; e += 2) if (!pon((d + e) & 3, 1 - x[d])) return false; }
        } return true;
    }
    bool propagar() { bool mas = true; vector<pair<int, int>> s; while (mas) { mas = false; for (int c = 0; c < N; c++) if (via(c)) { s.clear(); if (!local(c, s)) return false; for (auto& p : s) { v[p.first] = p.second; mas = true; } } } return true; }

    /// Tramos ya unidos: ni circulos cerrados ni llegar antes de tiempo; paradas en orden dentro de cada tramo.
    bool tramos(bool orden, vector<int>* rutaFin = nullptr) const {
        vector<int> p(nh), tam(nh, 1); for (int i = 0; i < nh; i++) p[i] = i; function<int(int)> f = [&](int a) { while (p[a] != a) a = p[a] = p[p[a]]; return a; }; int unidas = 0; for (int c = 0; c < N; c++) if (m.pareja(c) > c) { int a = f(hebra[c]), b = f(hebra[m.pareja(c)]); p[a] = b; tam[b] += tam[a]; } // un hoyo ya esta unido al otro
        for (int c = 0; c < N; c++) if (vdob[c] >= 0 && v[vdob[c]] >= 0) { int h = hebra[c], w = v[vdob[c]]; for (int k = 0; k < 2; k++) { int a = f(h + 2 * k), b = f(h + (w ? (k ? 1 : 3) : (k ? 3 : 1))); if (a == b) return false; p[a] = b; tam[b] += tam[a]; } }
        for (int e = 0; e < EA; e++) if (v[e] == 1) { int a = f(heb(ext[e].first, dirA[e])), b = f(heb(ext[e].second, op(dirA[e]))); if (a == b) return false; p[a] = b; tam[b] += tam[a]; unidas++; }
        int s = f(hebra[m.salida]), t = f(hebra[m.meta]); if (s == t && tam[s] < nh) return false;
        if (!orden || m.paradas.size() < 1) return true;
        // Recorre cada tramo desde una punta y mira los numeros de parada.
        vector<int> num(N, -1); for (size_t i = 0; i < m.paradas.size(); i++) num[m.paradas[i]] = i; vector<char> visto(nh, 0); int K = m.paradas.size();
        auto seguir = [&](int c, int d, vector<int>& ns, bool& meta) { // sale de c por d
            while (true) { int e = id[c][d]; if (e < 0 || v[e] != 1) return; int b = m.vec(c, d), en = op(d); visto[heb(b, en)] = 1; if (num[b] >= 0) ns.push_back(num[b]); if (b == m.meta) { meta = true; return; } if (b == m.salida) return; c = b; if (tipo[c] == AGUJERO) { c = m.pareja(c); visto[hebra[c]] = 1; for (int k = 0; k < 4; k++) if (masc[c] >> k & 1) d = k; continue; }
                if (tipo[c] == CRUCE) { d = op(en); continue; } if (tipo[c] == DOBLE) { int w = v[vdob[c]]; if (w < 0) return; d = (w ? 3 : 5) - en; if (!w && (en == 0 || en == 1)) d = 1 - en; continue; }  int sal = -1; for (int k = 0; k < 4; k++) if (k != en && val(c, k) == 1) sal = k; if (sal < 0) return; d = sal; } };
        { vector<int> ns; bool meta = false; int d0 = -1; for (int d = 0; d < 4; d++) if (val(m.salida, d) == 1) d0 = d; visto[hebra[m.salida]] = 1; if (d0 >= 0) seguir(m.salida, d0, ns, meta); for (size_t i = 0; i < ns.size(); i++) if (ns[i] != (int)i) return false; if (meta && (int)ns.size() != K) return false; }
        if (f(hebra[m.meta]) != f(hebra[m.salida])) { vector<int> ns; bool z = false; int d0 = -1; for (int d = 0; d < 4; d++) if (val(m.meta, d) == 1) d0 = d; visto[hebra[m.meta]] = 1; if (d0 >= 0) seguir(m.meta, d0, ns, z); for (size_t i = 0; i < ns.size(); i++) if (ns[i] != K - 1 - (int)i) return false; }
        for (int c = 0; c < N; c++) if (via(c) && num[c] >= 0 && !visto[heb(c, 0)]) { // tramo suelto con paradas: numeros seguidos
            vector<int> a, b; bool z = false; visto[hebra[c]] = 1; int q = 0; for (int d = 0; d < 4; d++) if (val(c, d) == 1) { if (q++ == 0) seguir(c, d, a, z); else seguir(c, d, b, z); }
            vector<int> t(b.rbegin(), b.rend()); t.push_back(num[c]); t.insert(t.end(), a.begin(), a.end()); if (t.size() > 1) { int s1 = t[1] - t[0]; if (s1 != 1 && s1 != -1) return false; for (size_t i = 1; i < t.size(); i++) if (t[i] - t[i - 1] != s1) return false; }
        } return true;
    }
    int primera() const { // arista sin saber que mas obliga: junto a una flexible o a lo ya sabido
        int mejor = -1, p = -1; for (int e = EA; e < E; e++) if (v[e] < 0) mejor = e; for (int e = 0; e < EA; e++) if (v[e] < 0) { int s = 0; for (int c : {ext[e].first, ext[e].second}) { for (int d = 0; d < 4; d++) s += val(c, d) >= 0; s += m.flexible(c); } if (s > p) { p = s; mejor = e; } } return mejor;
    }
    void contar(int tope, vector<vector<signed char>>& sols, bool orden, long& nodos, long maxNodos) {
        if (++nodos > maxNodos || (int)sols.size() >= tope) return; if (!propagar() || !tramos(orden)) return; int e = primera(); if (e < 0) { sols.push_back(v); return; }
        auto g = v; for (int w = 1; w >= 0; w--) { v = g; v[e] = w; contar(tope, sols, orden, nodos, maxNodos); } v = g;
    }
    int mascaraDe(const vector<signed char>& s, int c) const { if (vdob[c] >= 0) return s[vdob[c]] ? 9 : 3; int k = 0; for (int d = 0; d < 4; d++) if (id[c][d] >= 0 && s[id[c][d]] == 1) k |= 1 << d; return k; }
};

// ------------------------------------------------------------------ dificultad: resuelve como una persona
struct Medida { int locales = 0, circulos = 0, hipotesis = 0, largo = 0, fondo = 0; double puntos = 0; };
static Medida medir(const Mapa& m, const vector<signed char>& buena) {
    Aristas a(m); Medida r; // lo fijo se ve de entrada
    for (int c = 0; c < a.N; c++) if (a.via(c) && (m.tipo[c] == FIJA || m.tipo[c] == PUENTE || m.tipo[c] == PUNTA || m.tipo[c] == CRUCE || m.tipo[c] == DOBLE || m.tipo[c] == AGUJERO)) { vector<pair<int, int>> s; a.local(c, s); for (auto& p : s) a.v[p.first] = p.second; }
    while (true) {
        vector<pair<int, int>> s, primero; int hay = 0; for (int c = 0; c < a.N; c++) if (a.via(c)) { s.clear(); a.local(c, s); if (!s.empty()) { hay++; if (primero.empty()) primero = s; } }
        if (hay) { for (auto& p : primero) a.v[p.first] = p.second; r.locales++; r.puntos += 0.15 + 0.85 / hay; continue; }
        bool falta = false; for (int e = 0; e < a.E; e++) falta |= a.v[e] < 0; if (!falta) break;
        // Circulos, llegar antes de tiempo y orden de paradas.
        bool algo = false; for (int e = 0; e < a.E && !algo; e++) if (a.v[e] < 0) for (int w = 1; w >= (e < a.EA ? 1 : 0) && !algo; w--) { a.v[e] = w; bool bien = a.tramos(true); a.v[e] = bien ? -1 : 1 - w; if (!bien) { algo = true; r.circulos++; r.puntos += e < a.EA ? 3 : 4; } } if (algo) continue;
        // Suponer y ver donde se rompe: la suposicion mas corta.
        int mejorE = -1, mejorL = 1 << 30, mejorV = 0; for (int e = 0; e < a.E; e++) if (a.v[e] < 0) for (int w = 0; w < 2; w++) {
            if (buena[e] == w) continue; Aristas b = a; b.v[e] = w; int l = 1; bool roto = false; while (!roto) { bool mas = false; vector<pair<int, int>> q; for (int c = 0; c < b.N && !roto; c++) if (b.via(c)) { q.clear(); if (!b.local(c, q)) { roto = true; break; } if (!q.empty()) { for (auto& p : q) b.v[p.first] = p.second; l++; mas = true; } } if (!roto && !b.tramos(true)) roto = true; if (!mas) break; if (l >= mejorL) break; }
            if (roto && l < mejorL) { mejorL = l; mejorE = e; mejorV = 1 - w; } }
        if (mejorE >= 0) { a.v[mejorE] = mejorV; r.hipotesis++; r.largo = max(r.largo, mejorL); r.puntos += 5 + 0.45 * mejorL; }
        else { int e = a.primera(); a.v[e] = buena[e]; r.fondo++; r.puntos += 16; }
    } return r;
}
