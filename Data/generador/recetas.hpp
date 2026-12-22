// Que lleva cada nivel. Historia: N001-N130 gratis, N131-N1000 por temporadas. Terror: T001-T150. Futuro: F001-F100. Extras: X01-X10.
static double tramo(double x, initializer_list<pair<double, double>> l) { auto a = l.begin(); if (x <= a->first) return a->second; for (auto b = a + 1; b != l.end(); a = b, ++b) if (x <= b->first) return a->second + (b->second - a->second) * (x - a->first) / (b->first - a->first); return (l.end() - 1)->second; }
static void tamano(Receta& r, double dens) { int c = r.celdas; r.W = c <= 8 ? 3 : c <= 14 ? 4 : c <= 24 ? 5 : c <= 34 ? 6 : c <= 50 ? 7 : 8; r.H = max(r.W + 1, (int)ceil(c / (dens * r.W))); r.H += r.rios; r.H = min(r.H, 13); }

static Receta historia(int n) {
    Receta r; char b[16]; snprintf(b, 16, "N%03d", n); r.id = b; r.semilla = 7; int por = n <= 130 ? 13 : n <= 300 ? 17 : 20, base = n <= 130 ? 0 : n <= 300 ? 130 : n <= 700 ? 300 : 700, i = (n - base - 1) % por + 1, cap = (n - base - 1) / por; double s = (i - 1.0) / (por - 1); bool final = i == por;
    double nivel = tramo(n, {{1, 0}, {130, 1}, {131, .74}, {300, 1.18}, {301, .88}, {700, 1.42}, {701, 1.05}, {1000, 1.7}}) + (n > 13 ? (final ? .06 : s * .06 - .03 - (i % 3 == 1 ? .04 : 0)) : 0); // sube en sierra: afloja al empezar capitulo y uno de cada tres respira
    r.celdas = lround(n <= 13 ? tramo(n, {{1, 7}, {2, 9}, {3, 11}, {4, 12}, {5, 13}, {6, 14}, {8, 17}, {10, 19}, {12, 21}, {13, 23}}) : tramo(nivel, {{.05, 20}, {.2, 25}, {.4, 31}, {.7, 39}, {1, 48}, {1.3, 55}, {1.7, 62}}));
    r.q = final ? .95 : min(.9, .35 + .5 * s + .1 * min(1., nivel)); r.giros = n < 6 ? 1.1 : tramo(nivel, {{.05, 1.0}, {.3, .95}, {1, .95}, {1.7, 1.05}}); r.margen = n == 1 ? 0 : n <= 130 ? (final && n > 13 ? 6 : 8) : final ? 4 : 6; r.cands = n <= 130 ? 80 : 60; r.ordenes = 2;
    // Cinco clases de viaje que se turnan.
    const char* ronda = "vpvnrvpenrpn"; char k = final ? 'F' : ronda[(i - 1 + cap * 5) % 12]; double x = max(0., nivel); auto L = [&](double a, double b) { return (int)lround(a + (b - a) * min(1.7, x)); };
    if (n <= 13) { r.paraderos = n >= 3 && n != 5 && n != 6; r.casitas = n >= 5 && n != 8 && n != 11; r.rios = n == 8 || n == 9 || n == 11 || n == 13; if (n == 10) r.paraderos = 2, r.casitas = 0; if (n == 12) r.casitas = 2, r.paraderos = 0; if (n == 13) r.casitas = 1, r.paraderos = 2; int mv[] = {0, 1, 3, 5, 6, 8, 10}; if (n <= 6) r.moviles = mv[n]; r.ordenes = 0; r.q = n < 6 ? .2 : .5; tamano(r, n < 6 ? .62 : .72); return r; }
    r.paraderos = 1; r.casitas = 1; if (n >= 27) r.glorietas = 1;
    switch (k) {
        case 'v': r.paraderos = L(1, 2.2); r.casitas = L(1, 2.2); r.glorietas = L(0, 1.4); r.dobles = L(0.4, 2.6); r.rios = cap % 2; break;                 // vereda: largo y variado
        case 'p': r.paraderos = L(0, 1.2); r.casitas = L(2, 4.4); r.glorietas = L(.4, 2.6); r.dobles = L(0, 1.6); break;                                         // pueblo: muchas casas, hay que suponer
        case 'n': r.dobles = L(1.2, 4.6); r.cruces = L(1, 1.5); r.casitas = L(1, 1.8); r.glorietas = 0; break;                                                   // nudo: la carretera se toca a si misma
        case 'r': r.rios = n < 66 ? 1 : 2; r.casitas = L(1, 2.4); r.paraderos = L(1, 1.8); r.dobles = L(0, 2); r.cruces = L(.6, 1); break;                      // rio: puentes
        case 'e': r.casitas = L(1, 2); r.dobles = L(.4, 1.8); break;                                                                                             // engranes: losas amarradas
        default: r.paraderos = L(1, 2); r.casitas = L(1.6, 3); r.glorietas = L(.2, 1.4); r.dobles = L(1, 3.8); r.rios = 1; r.cruces = L(.4, 1); break; }        // cierre del capitulo
    if (n < 18) r.glorietas = 0; if (n < 22) r.dobles = 0; if (n == 14) r.cruces = 1, r.casitas = r.paraderos = 1; if (n == 18) r.glorietas = 1; if (n == 22) r.dobles = 1, r.cruces = 0; if (n < 30) r.dobles = min(r.dobles, 1);
    if (n >= 40) { bool e = k == 'e' || final || n == 40; if (n < 66) r.cadenas2 = e ? 1 + (n > 52) : 0; else if (n < 92) { r.cadenas3 = e || n == 66; r.cadenas2 = k == 'v' || e; } else { r.cadenas4 = (k == 'e' && i % 2) || n == 92; r.cadenas3 = e && !r.cadenas4 ? 1 + (n > 300) : k == 'v'; r.cadenas2 = k == 'p' || k == 'e'; } if (n > 130 && k == 'n') r.cadenas2 = 1; }
    tamano(r, tramo(nivel, {{.05, .72}, {.5, .77}, {1.2, .82}})); return r;
}

static Receta curva(int n) {
    Receta r; char b[16]; snprintf(b, 16, "T%03d", n); r.id = b; r.semilla = 32; r.terror = true; int cap = (n - 1) / 10, i = (n - 1) % 10 + 1; bool final = i == 10; double x = min(1.0, (n - 1) / 99.0);
    r.celdas = lround(tramo(n, {{1, 24}, {10, 32}, {11, 31}, {30, 39}, {60, 47}, {100, 60}, {101, 43}, {110, 50}, {111, 48}, {130, 57}, {150, 64}})) - (i == 1 ? 3 : 0); r.q = final ? .97 : .55 + .04 * i; r.giros = .85; r.margen = n <= 80 || (n > 100 && n <= 130) ? 2 : 0; r.cands = 80; r.ordenes = 2; // margen 2: un error se perdona, dos no
    r.paraderos = n < 4 ? 2 : 2 + (i % 2) + (cap > 5); r.casitas = 1 + (i % 3 == 0) + (cap > 6); r.glorietas = (i % 3 == 1) + (cap > 3); r.dobles = min(6, 1 + cap / 2 + (i % 4 == 0) + final); r.cruces = i % 4 == 2; r.rios = i % 5 == 3;
    if (n >= 11) r.fragiles = min(7, 2 + cap / 2 + (i % 2)); if (n >= 21) { r.sueltas = cap == 2 ? 1 + (i > 5) : cap == 6 || cap == 12 ? 3 : (i % 2) + (cap > 4); r.huecos = cap < 4 ? 1 : 2; }
    if (n >= 31) r.cadenas2 = cap == 3 ? 1 + (i > 5) : i % 2; if (n >= 51) r.cadenas3 = cap == 5 || i % 3 == 0; if (n >= 81) { r.cadenas4 = i % 3 == 1 || final; if (r.cadenas4) r.cadenas3 = 0; } if (n == 11) r.fragiles = 2; if (n == 21) r.sueltas = 1, r.huecos = 1; if (n <= 2) r.dobles = 1, r.casitas = 0;
    if (n > 100) { r.dobles = min(6, 2 + (cap - 10) / 2 + (i % 4 == 0) + final); r.sueltas = cap < 12 ? 1 : 1 + (i % 2); if (cap == 12) r.sueltas = 2 + final; r.casitas++; } // despues de los trece nombres se lleva a cada uno a su casa: mas casas, y vuelve a empezar mas suave
    tamano(r, tramo(x, {{0, .70}, {1, .80}})); return r;
}

/// Ruta 3013: se toca como la historia, con hoyos negros en parejas. Arranca suave (se abre en el nivel 20) y termina como el 400 de la historia.
static Receta futuro(int n) {
    Receta r; char b[16]; snprintf(b, 16, "F%03d", n); r.id = b; r.semilla = 3013; int cap = (n - 1) / 10, i = (n - 1) % 10 + 1; bool final = i == 10;
    double nivel = tramo(n, {{1, .02}, {5, .10}, {10, .24}, {11, .20}, {40, .62}, {70, .95}, {100, 1.32}}) + (n > 5 ? (final ? .06 : i % 3 == 1 ? -.05 : 0) : 0); auto L = [&](double a, double b) { return (int)lround(a + (b - a) * min(1.4, max(0., nivel))); };
    r.celdas = n <= 5 ? lround(tramo(n, {{1, 10}, {2, 13}, {3, 16}, {4, 18}, {5, 20}})) : lround(tramo(nivel, {{.05, 20}, {.2, 25}, {.4, 31}, {.7, 39}, {1, 48}, {1.3, 55}})); r.q = n <= 3 ? .2 : final ? .95 : .4 + .045 * i; r.giros = n <= 5 ? 1.05 : .95; r.margen = n == 1 ? 4 : cap < 4 ? 8 : final ? 5 : 7; r.cands = 70; r.ordenes = 2;
    r.hoyos = n <= 12 ? 1 : cap < 4 ? 1 + (i % 3 == 0) : cap < 7 ? 2 : 2 + (i % 2 == 0); if (final && r.hoyos < 3 && cap > 1) r.hoyos++;
    r.paraderos = n == 1 ? 1 : n <= 3 ? 2 : 1 + L(.4, 1.8) + (i % 2); r.casitas = n < 5 ? 0 : L(.6, 2) + (i % 3 == 2); r.glorietas = n < 7 ? 0 : (i % 3 == 0) + L(0, 1); r.dobles = n < 9 ? 0 : L(.3, 2.6) + (i % 4 == 0); r.cruces = n < 13 ? 0 : i % 4 == 2; r.rios = n >= 15 && i % 4 == 3;
    if (n >= 31) { r.cadenas2 = (i % 3 == 1 || final) + (cap > 5 && i % 2); if (cap >= 5) r.cadenas3 = i % 4 == 2 || final; if (cap >= 8) { r.cadenas4 = i % 5 == 0; if (r.cadenas4) r.cadenas3 = 0; } } if (n == 31) r.cadenas2 = 1;
    tamano(r, n <= 5 ? .60 : tramo(nivel, {{.05, .70}, {.5, .75}, {1.3, .80}})); return r;
}

static Receta extra(int c) { Receta r = historia(c == 1 ? 24 : min(130, c * 13)); char b[16]; snprintf(b, 16, "X%02d", c); r.id = b; r.semilla = 99; r.q = 1; r.margen = 4; r.cands = 160; if (c == 1) { r.dobles = 0; r.glorietas = 0; r.cruces = 1; } return r; }

static vector<Receta> recetas() { vector<Receta> v; for (int n = 1; n <= 1000; n++) v.push_back(historia(n)); for (int n = 1; n <= 150; n++) v.push_back(curva(n)); for (int n = 1; n <= 100; n++) v.push_back(futuro(n)); for (int c = 1; c <= 10; c++) v.push_back(extra(c)); return v; }
