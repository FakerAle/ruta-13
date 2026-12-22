// Genera los tableros de Ruta 13.   genera <salida.txt> [prefijo|desde-hasta] [candidatos] [hilos]
//   clang++ -O2 -std=c++17 -pthread genera.cpp -o genera
#include "mapa.hpp"
#include <atomic>
#include <cmath>
#include <cstring>
#include <mutex>
#include <queue>
#include <thread>

struct Receta {
    string id; int W = 5, H = 7, celdas = 20, moviles = 99, cruces = 0, dobles = 0, rios = 0, paraderos = 0, casitas = 0, glorietas = 0, ordenes = 3, cadenas2 = 0, cadenas3 = 0, cadenas4 = 0, fragiles = 0, sueltas = 0, huecos = 1, hoyos = 0;
    double q = 0.5, giros = 1.0; int margen = 6, cands = 40; bool terror = false; uint64_t semilla = 1;
};
struct Suelta { int a, b; vector<int> region; int pasos; };
struct Hecho { Mapa m; vector<int> ini; vector<vector<int>> cadenas; vector<Suelta> sueltas; int minimo = 0; Medida d; double nota = 1e9; bool vale = false; int cruces = 0, moviles = 0; };

static double azar01(Azar& a) { return (a() >> 11) * (1.0 / 9007199254740992.0); }
static int R(Azar& a, int x, int y) { return x + (int)(a() % (uint64_t)(y - x + 1)); }

/// Cuenta soluciones probando ademas cada sitio al que pueden ir las losas sueltas.
static int soluciones(const Mapa& m, const vector<Suelta>& su, int tope, vector<vector<signed char>>* sols, vector<vector<int>>* sitios, long maxNodos = 60000) {
    bool orden = m.paradas.size() > 1; int total = 0; vector<int> pos(su.size(), 0); long nodos = 0;
    while (true) {
        vector<char> t = m.tipo; vector<int> k = m.fin; bool buena = true;
        for (size_t i = 0; i < su.size(); i++) { int forma = m.fin[su[i].b]; for (int c : su[i].region) { t[c] = HUECO; k[c] = 0; } int c = su[i].region[pos[i]]; t[c] = SUELTA; k[c] = forma; buena &= c == su[i].b; }
        vector<vector<signed char>> s; Aristas a(m, &t, &k); a.contar(tope - total, s, orden, nodos, maxNodos); if (nodos > maxNodos) return -1;
        for (auto& x : s) { total++; if (sols) { vector<int> ms(m.n(), 0); for (int c = 0; c < m.n(); c++) if (a.via(c)) ms[c] = a.mascaraDe(x, c); sitios->push_back(ms); if (buena) sols->push_back(x); } }
        if (total >= tope) return total; size_t i = 0; for (; i < su.size(); i++) { if (++pos[i] < (int)su[i].region.size()) break; pos[i] = 0; } if (i == su.size()) return total;
    }
}

/// Toques que faltan en un grupo de losas amarradas. giros[i] = cuartos que le faltan a cada una.
static int pasosGrupo(const vector<int>& g, const vector<char>& rec, bool terror) {
    int n = g.size(), N = 1 << (2 * n), s0 = 0; for (int i = 0; i < n; i++) s0 |= (g[i] & 3) << (2 * i); auto listo = [&](int s) { for (int i = 0; i < n; i++) { int v = s >> (2 * i) & 3; if (rec[i] ? v & 1 : v) return false; } return true; };
    vector<int> d(N, -1); queue<int> q; d[s0] = 0; q.push(s0); while (!q.empty()) { int s = q.front(); q.pop(); if (listo(s)) return d[s]; for (int i = 0; i < n; i++) for (int sg = 1; sg >= (terror ? -1 : 1); sg -= 2) { int t = s; for (int j = 0; j < n; j++) if (abs(i - j) <= 1) { int v = t >> (2 * j) & 3; int dv = i == j ? -sg : terror ? sg : -sg; v = (v + dv) & 3; t = (t & ~(3 << (2 * j))) | v << (2 * j); } if (d[t] < 0) { d[t] = d[s] + 1; q.push(t); } } } return -1;
}

static bool intentar(const Receta& r, Azar& az, Hecho& h) {
    Camino cam(r.W, r.H, az); // rios: filas enteras, nunca en los bordes ni pegadas
    if (r.rios) { vector<int> f; for (int y = 2; y < r.H - 2; y++) f.push_back(y); shuffle(f.begin(), f.end(), az); int k = 0; for (int y : f) if (k < r.rios && !(y > 1 && (cam.rio[y - 1] || cam.rio[y - 2])) && !(cam.rio[y + 1] || (y + 2 < r.H && cam.rio[y + 2]))) { cam.rio[y] = 1; k++; } if (k < r.rios) return false; }
    int S = (r.H - 1) * r.W + R(az, 0, r.W - 1), M = R(az, 0, r.W - 1); if (!cam.inicial(S, M, r.hoyos)) return false;
    if ((int)cam.P.size() > r.celdas + 2 && r.celdas > 12) return false; if (!cam.crecer(r.celdas, r.cruces + r.dobles)) return false;
    vector<int> dob; { vector<int> x; for (int c = 0; c < r.W * r.H; c++) if (cam.uso[c] == 2) x.push_back(c); shuffle(x.begin(), x.end(), az); int q = max(0, (int)x.size() - r.cruces); if (q < r.dobles || q > r.dobles + (r.dobles > 1)) return false; x.resize(q); for (int c : x) { cam.doblar(c); dob.push_back(c); } }
    Mapa& m = h.m; m = Mapa(); m.W = r.W; m.H = r.H; m.camino = cam.P; m.salida = S; m.meta = M; m.par = cam.par; int N = r.W * r.H; m.tipo.assign(N, TERRENO); m.fin.assign(N, 0);
    for (int c = 0; c < N; c++) if (cam.rio[c / r.W]) m.tipo[c] = RIO; auto& P = m.camino; vector<int> veces(N, 0); for (int c : P) veces[c]++;
    for (size_t i = 0; i < P.size(); i++) { int c = P[i], k = 0; if (i && m.par[c] != P[i - 1]) k |= 1 << m.dirDe(c, P[i - 1]); if (i + 1 < P.size() && m.par[c] != P[i + 1]) k |= 1 << m.dirDe(c, P[i + 1]); if (m.fin[c] && !(m.fin[c] & 1) && find(dob.begin(), dob.end(), c) != dob.end()) m.fin[c] = 0; if (!(m.fin[c] & 1) || find(dob.begin(), dob.end(), c) == dob.end()) m.fin[c] |= k; }
    h.cruces = 0; for (int c = 0; c < N; c++) if (veces[c]) { if (veces[c] == 2 && m.fin[c] != 15) { m.tipo[c] = DOBLE; if (m.fin[c] != 3 && m.fin[c] != 9) return false; } else if (veces[c] == 2) { m.tipo[c] = CRUCE; h.cruces++; } else if (cam.rio[c / r.W]) { m.tipo[c] = PUENTE; if (m.fin[c] != 5) return false; } else m.tipo[c] = m.par[c] >= 0 ? AGUJERO : MOVIL; } m.tipo[S] = m.tipo[M] = PUNTA; if (h.cruces > r.cruces + (r.cruces > 0)) return false;
    if (r.rios) { int p = 0; for (int c = 0; c < N; c++) p += m.tipo[c] == PUENTE; if (p < (r.hoyos ? 1 : r.rios)) return false; } // con hoyos el rio tambien se pasa por dentro

    // Paradas y glorietas, repartidas a lo largo del viaje.
    int K = r.paraderos + r.casitas; vector<int> cand; for (size_t i = 2; i + 2 < P.size(); i++) if (m.tipo[P[i]] == MOVIL) cand.push_back(i); if ((int)cand.size() < (K + r.glorietas) * 2) return false; vector<char> clase(K, 'p'); for (int i = 0; i < r.casitas; i++) clase[i] = 'c'; shuffle(clase.begin(), clase.end(), az);
    auto pegada = [&](int c) { for (int d = 0; d < 4; d++) { int v = m.vec(c, d); if (v >= 0 && m.flexible(v)) return true; } return false; };
    for (int i = 0; i < K; i++) { int desde = cand.size() * i / K, hasta = cand.size() * (i + 1) / K - 1; if (hasta < desde) return false; bool ok = false; for (int t = 0; t < 12 && !ok; t++) { int c = P[cand[R(az, desde, hasta)]]; if (m.tipo[c] != MOVIL || pegada(c) || find(m.paradas.begin(), m.paradas.end(), c) != m.paradas.end()) continue; m.tipo[c] = clase[i] == 'c' ? CASITA : r.terror ? MOVIL : FIJA; m.paradas.push_back(c); ok = true; } if (!ok) return false; }
    for (int i = 0; i < r.glorietas; i++) { bool ok = false; for (int t = 0; t < 20 && !ok; t++) { int c = P[cand[R(az, 0, cand.size() - 1)]]; if (m.tipo[c] != MOVIL || pegada(c) || find(m.paradas.begin(), m.paradas.end(), c) != m.paradas.end()) continue; m.tipo[c] = GLORIETA; ok = true; } if (!ok) return false; }

    // Losas sueltas: la losa empieza fuera del camino, al lado de su hueco.
    h.sueltas.clear(); vector<char> zona(N, 0); auto tocaZona = [&](int c) { if (zona[c]) return true; for (int d = 0; d < 4; d++) { int v = m.vec(c, d); if (v >= 0 && zona[v]) return true; } return false; };
    for (int i = 0; i < r.sueltas; i++) { bool ok = false; for (int t = 0; t < 60 && !ok; t++) {
        int b = P[cand[R(az, 0, cand.size() - 1)]]; if (m.tipo[b] != MOVIL || tocaZona(b) || find(m.paradas.begin(), m.paradas.end(), b) != m.paradas.end()) continue; vector<int> as; for (int d = 0; d < 4; d++) { int v = m.vec(b, d); if (v >= 0 && m.tipo[v] == TERRENO && !tocaZona(v)) as.push_back(v); } if (as.empty()) continue; int a = as[az() % as.size()]; Suelta s; s.a = a; s.b = b; s.region = {a, b}; s.pasos = 1;
        vector<int> ex; for (int c : {a, b}) for (int d = 0; d < 4; d++) { int v = m.vec(c, d); if (v >= 0 && v != a && v != b && m.tipo[v] == TERRENO && !tocaZona(v) && find(ex.begin(), ex.end(), v) == ex.end()) ex.push_back(v); } shuffle(ex.begin(), ex.end(), az); for (int j = 0; j < (int)ex.size() && j < r.huecos; j++) s.region.push_back(ex[j]);
        if ((int)s.region.size() < 2 + min(1, r.huecos)) continue; for (int c : s.region) zona[c] = 1; h.sueltas.push_back(s); ok = true; } if (!ok) return false; }
    for (auto& s : h.sueltas) m.tipo[s.b] = SUELTA; // en la solucion esta en b

    // Fijar lo justo para que haya una sola forma de usarlo todo.
    int puestas = 0, movs = 0; for (int c = 0; c < N; c++) movs += m.tipo[c] == MOVIL; int tope = max(4, movs / 3);
    vector<vector<signed char>> sols; while (true) {
        sols.clear(); vector<vector<int>> ms; int n = soluciones(m, h.sueltas, 2, &sols, &ms); if (n < 1) return false; if (n == 1) break; if (puestas >= tope) return false;
        vector<int> dif; const vector<int>* otra = nullptr; for (auto& x : ms) { bool igual = true; for (int c = 0; c < N; c++) if (m.via(c) && x[c] != m.fin[c]) igual = false; if (!igual) { otra = &x; break; } } if (!otra) return false;
        for (int c = 0; c < N; c++) if (m.tipo[c] == MOVIL && (*otra)[c] != m.fin[c]) dif.push_back(c); if (dif.empty()) { // solo cambian las curvas dobles: una parada mas obliga a pasar en orden
            if ((int)m.paradas.size() >= K + r.ordenes) return false; int c = -1; for (int t = 0; t < 30; t++) { int x = P[cand[R(az, 0, cand.size() - 1)]]; if (m.tipo[x] == MOVIL && !zona[x] && find(m.paradas.begin(), m.paradas.end(), x) == m.paradas.end()) { c = x; break; } } if (c < 0) return false; if (!r.terror) m.tipo[c] = FIJA; m.paradas.push_back(c); sort(m.paradas.begin(), m.paradas.end(), [&](int a, int b) { return find(P.begin(), P.end(), a) < find(P.begin(), P.end(), b); }); continue; }
        m.tipo[dif[az() % dif.size()]] = FIJA; puestas++;
    }
    if (sols.size() != 1) return false; { vector<int> l; for (int c = 0; c < N; c++) if (m.tipo[c] == MOVIL) l.push_back(c); shuffle(l.begin(), l.end(), az); while ((int)l.size() > r.moviles) { m.tipo[l.back()] = FIJA; l.pop_back(); } }

    h.d = medir(m, sols[0]); h.d.puntos += r.cadenas2 * 2 + r.cadenas3 * 8 + r.cadenas4 * 14 + r.fragiles * 0.7 + h.sueltas.size() * 5 + [&] { double x = 0; for (auto& s : h.sueltas) x += 3 * (s.region.size() - 2); return x; }();

    // Desordenar.
    h.ini = m.fin; h.cadenas.clear(); vector<char> usada(N, 0); vector<int> mov; for (int c = 0; c < N; c++) if (m.tipo[c] == MOVIL || m.tipo[c] == DOBLE) mov.push_back(c); shuffle(mov.begin(), mov.end(), az); h.minimo = 0;
    auto cadena = [&](int largo) { for (int c : mov) { if (usada[c]) continue; vector<int> l = {c}; while ((int)l.size() < largo) { vector<int> v; for (int d = 0; d < 4; d++) { int b = m.vec(l.back(), d); if (b >= 0 && (m.tipo[b] == MOVIL || m.tipo[b] == DOBLE) && !usada[b] && find(l.begin(), l.end(), b) == l.end()) v.push_back(b); } if (v.empty()) break; l.push_back(v[az() % v.size()]); } if ((int)l.size() < largo) continue;
        vector<char> rec; for (int x : l) rec.push_back(m.dosGiros(x)); vector<vector<int>> op; int n = 1 << (2 * largo); for (int s = 1; s < n; s++) { vector<int> g; for (int i = 0; i < largo; i++) g.push_back(s >> (2 * i) & 3); bool bien = true; for (int i = 0; i < largo; i++) if (rec[i] && g[i] > 1) bien = false; if (!bien) continue; int p = pasosGrupo(g, rec, r.terror); if (p >= (largo > 2 ? 2 : 1) && p <= (largo > 3 ? 4 : 3)) { g.push_back(p); op.push_back(g); } } if (op.empty()) continue; auto g = op[az() % op.size()]; for (int i = 0; i < largo; i++) { usada[l[i]] = 1; h.ini[l[i]] = girar(m.fin[l[i]], 4 - g[i]); } h.minimo += g[largo]; h.cadenas.push_back(l); return true; } return false; };
    for (int i = 0; i < r.cadenas4; i++) if (!cadena(4)) return false; for (int i = 0; i < r.cadenas3; i++) if (!cadena(3)) return false; for (int i = 0; i < r.cadenas2; i++) if (!cadena(2)) return false;
    int fr = 0; for (int c : mov) if (fr < r.fragiles && !usada[c] && m.tipo[c] == MOVIL) { m.tipo[c] = FRAGIL; usada[c] = 1; fr++; bool rc = m.dosGiros(c); h.ini[c] = girar(m.fin[c], rc ? 1 : (az() & 1) ? 1 : 3); h.minimo++; }
    for (auto& s : h.sueltas) { bool rc = recta(m.fin[s.b]); int k = R(az, 0, rc ? 1 : 3); h.ini[s.a] = girar(m.fin[s.b], 4 - k); h.ini[s.b] = 0; h.minimo += s.pasos + (rc ? k & 1 : k == 2 ? 2 : k ? 1 : 0); }
    vector<int> sueltos; for (int c : mov) if (!usada[c]) sueltos.push_back(c); int meta = max(1, (int)lround((mov.size() + h.sueltas.size()) * r.giros)); vector<int> k(N, 0); auto vale = [&](int c, int x) { return m.dosGiros(c) ? x & 1 : r.terror ? (x == 3 ? 1 : x) : x; }; int suma = h.minimo;
    for (int c : sueltos) { k[c] = m.dosGiros(c) ? 1 : R(az, 1, 3); suma += vale(c, k[c]); } // despues se recorta o se estira hasta el numero de giros pedido
    for (int t = 0; t < 4000 && suma != meta && !sueltos.empty(); t++) { int c = sueltos[az() % sueltos.size()]; int x = m.dosGiros(c) ? R(az, 0, 1) : R(az, 0, 3); int s = suma - vale(c, k[c]) + vale(c, x); if (abs(s - meta) <= abs(suma - meta) && (x || azar01(az) < 0.25)) { k[c] = x; suma = s; } }
    for (int c : sueltos) h.ini[c] = girar(m.fin[c], 4 - k[c]); h.minimo = suma; h.moviles = mov.size() + h.sueltas.size(); if (h.minimo < 1) return false;
    h.vale = true; return true;
}

static string texto(const Receta& r, const Hecho& h) {
    const Mapa& m = h.m; string s = r.id + "|" + to_string(m.W) + "|" + to_string(m.H) + "|" + to_string(m.salida) + "|" + to_string(m.meta) + "|" + to_string(h.minimo) + "|" + to_string(h.minimo + r.margen) + "|"; vector<char> t = m.tipo; vector<int> f = m.fin, i = h.ini;
    for (auto& x : h.sueltas) { int forma = m.fin[x.b]; for (int c : x.region) { t[c] = HUECO; f[c] = i[c] == 0 || c != x.a ? 0 : i[c]; } t[x.a] = SUELTA; f[x.a] = forma; i[x.a] = h.ini[x.a]; for (int c : x.region) if (c != x.a) { i[c] = 0; f[c] = 0; } }
    const char* X = "0123456789abcdef"; for (int c = 0; c < m.n(); c++) { bool red = t[c] == GLORIETA || t[c] == CASITA; s += t[c]; s += red ? '0' : X[i[c]]; s += red ? '0' : X[f[c]]; } s += "|"; for (size_t k = 0; k < m.paradas.size(); k++) s += (k ? "," : "") + to_string(m.paradas[k]); s += "|"; for (size_t k = 0; k < h.cadenas.size(); k++) { if (k) s += ","; for (size_t j = 0; j < h.cadenas[k].size(); j++) s += (j ? "-" : "") + to_string(h.cadenas[k][j]); } s += "|"; for (size_t k = 0; k < h.sueltas.size(); k++) s += (k ? "," : "") + to_string(h.sueltas[k].a) + ">" + to_string(h.sueltas[k].b);
    char b[32]; snprintf(b, 32, "|%d", (int)lround(h.d.puntos)); s += b; string o; for (int c = 0; c < m.n(); c++) if (m.pareja(c) > c) o += (o.empty() ? "" : ",") + to_string(c) + "-" + to_string(m.par[c]); return o.empty() ? s : s + "|" + o;
}

#include "recetas.hpp"

int main(int n, char** v) {
    string sal = v[1], cual = n > 2 ? v[2] : ""; int cands = n > 3 ? atoi(v[3]) : 40, hilos = n > 4 ? atoi(v[4]) : 6; vector<Receta> rs; for (auto& r : recetas()) if (cual.empty() || r.id.compare(0, cual.size(), cual) == 0 || (cual.find('-') != string::npos && r.id >= cual.substr(0, cual.find('-')) && r.id <= cual.substr(cual.find('-') + 1) && r.id[0] == cual[0])) rs.push_back(r);
    vector<string> lineas(rs.size()), info(rs.size()); atomic<int> sig(0); mutex mx; int hechos = 0; auto obra = [&] { while (true) { int i = sig++; if (i >= (int)rs.size()) return; const Receta& r = rs[i]; Azar az(r.semilla * 1000003ULL + hash<string>()(r.id)); vector<Hecho> l; long t = 0; int pide = max(r.cands * cands / 40, 1); for (; t < 600000 && (int)l.size() < pide; t++) { Hecho h; if (intentar(r, az, h)) l.push_back(h); if (t > 150000 && l.size() >= 4) break; }
            stable_sort(l.begin(), l.end(), [](const Hecho& a, const Hecho& b) { return a.d.puntos < b.d.puntos; }); Hecho mejor; if (!l.empty()) mejor = l[min(l.size() - 1, (size_t)(r.q * (l.size() - 1) + 0.5))];
            char b[300]; if (!mejor.vale) snprintf(b, 300, "%s SIN TABLERO", r.id.c_str()); else { lineas[i] = texto(r, mejor); snprintf(b, 300, "%s %dx%d via %zu fijas %d mov %d min %d puntos %.0f q%.2f (loc %d circ %d hip %d largo %d fondo %d) dobles %d cruces %d paradas %zu cad %zu suel %zu intentos %ld", r.id.c_str(), r.W, r.H, mejor.m.camino.size(), (int)count(mejor.m.tipo.begin(), mejor.m.tipo.end(), FIJA), mejor.moviles, mejor.minimo, mejor.d.puntos, r.q, mejor.d.locales, mejor.d.circulos, mejor.d.hipotesis, mejor.d.largo, mejor.d.fondo, (int)count(mejor.m.tipo.begin(), mejor.m.tipo.end(), DOBLE), mejor.cruces, mejor.m.paradas.size(), mejor.cadenas.size(), mejor.sueltas.size(), t); } info[i] = b; lock_guard<mutex> g(mx); if (++hechos % 100 == 0) fprintf(stderr, "%d de %zu\n", hechos, rs.size()); } };
    vector<thread> th; for (int i = 0; i < hilos; i++) th.emplace_back(obra); for (auto& t : th) t.join(); FILE* f = fopen(sal.c_str(), "w"); for (auto& l : lineas) if (!l.empty()) fprintf(f, "%s\n", l.c_str()); fclose(f); for (auto& s : info) puts(s.c_str());
}
