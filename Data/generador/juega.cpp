// Jugadores de mentira: cuantos ganan cada nivel segun lo que miran hacia delante antes de tocar.   juega <tableros.txt> [partidas]
#include "mapa.hpp"
#include <cstdlib>
#include <cmath>
#include <fstream>
#include <iostream>
#include <sstream>
#include <thread>
struct Tab { string id; int W, H, S, M, mi, li; vector<char> t; vector<int> ini, fin, par, pareja; vector<vector<int>> cad; bool raro = false; };
static vector<string> corta(const string& s, char c) { vector<string> r; string x; stringstream f(s); while (getline(f, x, c)) r.push_back(x); if (!s.empty() && s.back() == c) r.push_back(""); return r; }
static Tab lee(const string& l) { auto p = corta(l, '|'); Tab b; b.id = p[0]; b.W = stoi(p[1]); b.H = stoi(p[2]); b.S = stoi(p[3]); b.M = stoi(p[4]); b.mi = stoi(p[5]); b.li = stoi(p[6]); auto h = [](char c) { return c <= '9' ? c - '0' : c - 'a' + 10; }; for (int i = 0; i < b.W * b.H; i++) { b.t.push_back(p[7][i * 3]); b.ini.push_back(h(p[7][i * 3 + 1])); b.fin.push_back(h(p[7][i * 3 + 2])); } for (auto& x : corta(p[8], ',')) if (!x.empty()) b.par.push_back(stoi(x)); for (auto& x : corta(p[9], ',')) if (!x.empty()) { vector<int> v; for (auto& y : corta(x, '-')) v.push_back(stoi(y)); b.cad.push_back(v); } b.raro = !p[10].empty(); b.pareja.assign(b.t.size(), -1); if (p.size() > 12) for (auto& x : corta(p[12], ',')) if (!x.empty()) { auto y = corta(x, '-'); int a = stoi(y[0]), c = stoi(y[1]); b.pareja[a] = c; b.pareja[c] = a; } return b; }

/// Arma la ruta desde el bus. En cada curva elige un lado que no choque en los proximos `mira` pasos; si se equivoca, devuelve y paga los giros.
struct Jugador {
    const Tab& b; int mira; Azar az; vector<int> cur; vector<int> uso; int giros = 0; long pasos = 0, tope; int total = 0, ord = 0; vector<int> num; bool cuidado;
    Jugador(const Tab& x, int m, uint64_t s) : b(x), mira(m), az(s), cur(x.ini), uso(x.t.size(), 0), tope(1500), num(x.t.size(), -1), cuidado(m >= 3) { for (size_t i = 0; i < b.t.size(); i++) if (via(i)) total += dos(i) ? 2 : 1; for (size_t i = 0; i < b.par.size(); i++) num[b.par[i]] = i; }
    bool via(int c) const { char t = b.t[c]; return t != '.' && t != '~' && t != 'h'; } bool dos(int c) const { return b.t[c] == 'x' || b.t[c] == 'b'; } bool flex(int c) const { return b.t[c] == 'g' || b.t[c] == 'c'; }
    static int op(int d) { return d == 4 ? 4 : ::op(d); } // 4 = por el hoyo
    int vec(int c, int d) const { if (d == 4) return b.pareja[c]; int x = c % b.W + DX[d], y = c / b.W + DY[d]; return x < 0 || y < 0 || x >= b.W || y >= b.H ? -1 : y * b.W + x; }
    bool fija(int c) const { char t = b.t[c]; return t == 'f' || t == 'p' || t == 's' || t == 'o'; }
    /// Salidas posibles entrando a c por en (mascara que habria que dejar).
    void salidas(int c, int en, vector<pair<int, int>>& r) const { r.clear(); char t = b.t[c]; if (t == 'x') { r.push_back({op(en), 15}); return; } if (t == 'o') { if (en != 4) r.push_back({4, 0}); else for (int d = 0; d < 4; d++) if (b.fin[c] >> d & 1) r.push_back({d, 0}); return; } if (flex(c)) { for (int d = 0; d < 4; d++) if (d != en) r.push_back({d, 0}); return; } if (fija(c)) { int k = b.fin[c]; if (!(k >> en & 1)) return; for (int d = 0; d < 4; d++) if (d != en && k >> d & 1) r.push_back({d, k}); return; }
        if (t == 'b' && uso[c] == 1) { int k = cur[c]; if (!(k >> en & 1)) k = 15 ^ k; for (int d = 0; d < 4; d++) if (d != en && k >> d & 1) r.push_back({d, 0}); return; } if (recta(b.ini[c]) ) { r.push_back({op(en), 1 << en | 1 << op(en)}); return; } for (int s = 1; s <= 3; s += 2) { int d = (en + s) & 3; r.push_back({d, 1 << en | 1 << d}); } }
    bool entra(int v, int en) const { return v >= 0 && via(v) && uso[v] < (dos(v) ? 2 : 1) && v != b.S && (!fija(v) || en == 4 || b.fin[v] >> en & 1); }
    bool sigue(int c, int en, int n, int hechas, int o) { // hay forma de avanzar n pasos desde aqui
        if (c == b.M) return hechas == total && o == (int)b.par.size(); if (!n) return true; vector<pair<int, int>> s; salidas(c, en, s); for (auto& p : s) { int v = vec(c, p.first), e = op(p.first); if (!entra(v, e)) continue; int o2 = o; if (num[v] >= 0) { if (cuidado && num[v] != o) continue; o2++; } uso[v]++; int g = cur[v]; bool ok = sigue(v, e, n - 1, hechas + 1, o2); uso[v]--; cur[v] = g; if (ok) return true; } return false; }
    bool sola(int c) { for (int d = 0; d < 4; d++) { int v = vec(c, d); if (v < 0 || !via(v) || uso[v] || v == b.M || v == b.S) continue; int k = b.t[v] == 'o' && !uso[b.pareja[v]]; for (int e = 0; e < 4; e++) { int w = vec(v, e); if (w >= 0 && via(w) && (uso[w] < (dos(w) ? 2 : 1) || w == c)) k++; } if (k < 2) return true; } return false; }
    void poner(int c, int k) { if (!k || b.t[c] == 'x' || fija(c) || flex(c)) return; if (b.t[c] == 'b') { if (cur[c] != k && (15 ^ cur[c]) != k) { cur[c] = girar(cur[c], 1); giros++; } return; } while (cur[c] != k) { cur[c] = girar(cur[c], 1); giros++; } }
    bool arma(int c, int en, int hechas, int o) {
        if (++pasos > tope) return false; if (c == b.M) return hechas == total && o == (int)b.par.size(); vector<pair<int, int>> s, a, z; if (c == b.S) { for (int d = 0; d < 4; d++) if (b.fin[c] >> d & 1) s.push_back({d, b.fin[c]}); } else salidas(c, en, s); shuffle(s.begin(), s.end(), az); int antes = cur[c];
        for (auto& p : s) { int v = vec(c, p.first), e = op(p.first); if (!entra(v, e)) continue; int o2 = o; if (num[v] >= 0) { if (num[v] != o && mira > 1) continue; o2 = num[v] == o ? o + 1 : -99; } uso[v]++; bool bien = sigue(v, e, mira - 1, hechas + 1, o2); if (bien && cuidado && sola(c)) bien = false; uso[v]--; if (bien) a.push_back(p); }
        for (auto& p : a) { int v = vec(c, p.first), e = op(p.first); poner(c, p.second); int o2 = o; if (num[v] >= 0) o2 = num[v] == o ? o + 1 : -99; uso[v]++; if (arma(v, e, hechas + 1, o2)) return true; uso[v]--; if (pasos > tope) return false; } (void)antes; return false; }
};
int main(int n, char** v) {
    ifstream f(v[1]); string l; vector<Tab> ts; while (getline(f, l)) if (!l.empty()) ts.push_back(lee(l)); int N = n > 2 ? atoi(v[2]) : 60, grupo = n > 3 ? atoi(v[3]) : 10; atomic<int> sig(0); vector<array<vector<int>, 3>> ex(ts.size());
    auto obra = [&] { while (true) { int i = sig++; if (i >= (int)ts.size()) return; auto& b = ts[i]; if (b.raro) continue; int k = 0; for (int m : {1, 3, 7}) { for (int j = 0; j < N; j++) { Jugador p(b, m, j * 7919 + 13); bool ok = p.arma(b.S, -1, 1, 0); ex[i][k].push_back(ok ? p.giros - b.mi : 9999); } k++; } } }; vector<thread> th; for (int i = 0; i < 6; i++) th.emplace_back(obra); for (auto& t : th) t.join();
    const char* q[] = {"impulsivo", "normal", "cuidadoso"}; for (size_t i = 0; i < ts.size(); i += grupo) { printf("%s-%s", ts[i].id.c_str(), ts[min(ts.size() - 1, i + grupo - 1)].id.c_str()); for (int k = 0; k < 3; k++) { double g = 0; int c = 0; vector<int> t; for (size_t j = i; j < min(ts.size(), i + grupo); j++) if (!ex[j][k].empty()) { int w = 0; for (int x : ex[j][k]) { w += x <= ts[j].li - ts[j].mi; t.push_back(x); } g += 100.0 * w / N; c++; } if (!c) continue; sort(t.begin(), t.end()); printf("   %s gana %3.0f%% (le sobran giros: mitad %d, 8 de 10 %d)", q[k], g / c, t[t.size() / 2], t[t.size() * 8 / 10]); } puts(""); }
}
