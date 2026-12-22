# -*- coding: utf-8 -*-
"""Iconos de la segunda entrega, con el mismo estudio y acabado que r13_iconos.py.
Uso: Blender -b -P r13_iconos2.py -- [Icono...] [muestras]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r13_iconos as I
from r13_iconos import *
from r13_texturas import sm, mez
C3 = lambda s, h, w: np.broadcast_to(hexa(s), (h, w, 3))
def plano(tx, w, h, M, pts=None):
    """cara plana con su textura (uv 0..1 en w x h)"""
    pts = pts or [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts])
    for l in f.loops: l[luv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
    return malla(bm, tx, M)
def cinta_pts(eje, anchos):
    """franja plana: eje 2D suave y ancho por punto -> poligono"""
    P = [Vector(p) for p in eje]; L, Rr = [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-t.y, t.x)); a = anchos(i / (len(P) - 1)); L.append(tuple(p + n * a)); Rr.append(tuple(p - n * a))
    return L + Rr[::-1]
def antih(pts): return pts if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else pts[::-1]
def losita(M, l=.9, g=.22, oscura=True):
    """losa del tablero en juguete: marco, piedra y un codo de via"""
    q = lambda a, r: redondea([(-a, -a), (a, -a), (a, a), (-a, a)], r, 10); a = l / 2; placa([q(a, .13 * l), q(a * .80, .09 * l)[::-1]], g, .035 * l, im('marco hierro', '#7F93B8', .75, .30, .5, '#3A5C9A', .16) if oscura else oro(), M); placa(q(a * .86, .08 * l), g * .72, .01, im('piedra', '#2E5A58', 0, .55, .4, '#1C6E64', .25) if oscura else im('pasto', '#4CA83A', 0, .5, .4, None, .15), M)
    n = 18; c = (a * .84, a * .84); rr, h = a * .84, .24 * l
    def arco(r, inv=False): P = [(c[0] - r * math.cos(math.pi / 2 * i / n), c[1] - r * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]; return P[::-1] if inv else P
    placa(antih(arco(rr + h) + arco(rr - h, True)), g * .90, .01, im('asfalto', '#1B1E30', 0, .5, .5, '#2A3560', .10), M)
    for k in range(3):
        t0, t1 = (k + .28) / 3, (k + .76) / 3; P = lambda r, t: (c[0] - r * math.cos(math.pi / 2 * t), c[1] - r * math.sin(math.pi / 2 * t)); w = .030 * l; placa(antih([P(rr + w, t0 + (t1 - t0) * j / 5) for j in range(6)] + [P(rr - w, t1 - (t1 - t0) * j / 5) for j in range(6)]), g * .95, .004, im('raya', '#FFDF8A', 0, .4, .4, '#FFC040', .9, 0), M)
    return M

def vaho(nombre, tex, fuerza=1.0):
    """lamina de luz o de neblina: color y alfa salen de la textura"""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex, check_existing=False); e = N('ShaderNodeEmission'); e.inputs[1].default_value = fuerza; tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(t.outputs[0], e.inputs[0]); L(t.outputs[1], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m
def _haz_tex():
    n = 256; y, x = np.mgrid[0:n, 0:n] / (n - 1); a = (1 - sm(.0, 1.0, y)) ** 1.6 * sm(1.0, .25, np.abs(x - .5) / (.07 + .43 * y)); guardar_png(TMP + '_haz.png', np.dstack([C3('#FFE7A0', n, n), a * .85])); return TMP + '_haz.png'
def _nie_tex():
    n = 256; y, x = np.mgrid[0:n, 0:n] / (n - 1); a = np.exp(-((y - .5 - .05 * np.sin(x * 9)) / .16) ** 2) * sm(0, .35, x) * sm(1, .65, x) * (.75 + .25 * np.sin(x * 23 + y * 6)); guardar_png(TMP + '_nie.png', np.dstack([C3('#A8F5D4', n, n), a * .62])); return TMP + '_nie.png'

# ------------------------------------------------------------------ La curva 32
def _luna_tex():
    n = 512; y, x = np.mgrid[0:n, 0:n] / n; c = C3('#E9FFD2', n, n).copy()
    for a, b, r, k in ((.36, .40, .12, .5), (.60, .30, .08, .45), (.64, .58, .15, .5), (.40, .68, .08, .42), (.22, .55, .06, .4), (.52, .80, .05, .4), (.78, .44, .05, .35)): d = np.hypot(x - a, y - b); c = mez(c, C3('#8FD6A0', n, n), sm(r, r * .55, d) * k)
    guardar_png(TMP + '_luna.png', c); return TMP + '_luna.png'
def _cielo_tex():
    n = 700; y, x = np.mgrid[0:n, 0:n] / n; c = mez(C3('#071B2E', n, n).copy(), C3('#1C6A66', n, n), sm(.05, .75, y)); d = np.hypot(x - .42, y - .335); c = mez(c, C3('#7FE6B4', n, n), sm(.44, .12, d) ** 1.6 * .75); rng = np.random.default_rng(9)
    for _ in range(34): a, b = rng.random(2); r = rng.uniform(.0028, .006); c = mez(c, C3('#F2FFE8', n, n), sm(r, r * .4, np.hypot(x - a, y - b * .55)))
    guardar_png(TMP + '_cielo.png', c); return TMP + '_cielo.png'
def Curva32():
    M = Vf; hi = im('hierro', '#3E4C6E', .80, .32, .5, '#274A7A', .22); Ra = 1.0; aro = 1.16
    placa([circulo(aro, 96), circulo(Ra - .02, 96)[::-1]], .34, .07, hi, M @ T(0, 0, -.04), 8); malla(bm_tubo([(x, y, .30) for x, y in circulo(1.07, 96)], .026, 10, cerrado=True), oro(), M)
    plano(im('cielo t', '#FFFFFF', 0, .7, 0, None, 1.0, 0, _cielo_tex()), 2.1, 2.1, M @ T(0, 0, .02), circulo(1.04, 96))
    plano(im('luna', '#FFFFFF', 0, .9, 0, None, .42, 0, _luna_tex()), .84, .84, M @ T(-.17, .36, .06), circulo(.40, 64))
    moldes = lambda z, g=.6: placa(circulo(Ra - .005, 96), g, 0, hi, M @ T(0, 0, z), 0)
    def capa(pts, z, g, col, em, f=.28, r=.05): dentro(placa(redondea(pts, r), g, .014, im('c' + col, col, 0, .55, .25, em, f), M @ T(0, 0, z)), moldes(z - .1))
    capa([(-1.2, -1.2), (1.2, -1.2), (1.2, .12), (.92, .40), (.74, .26), (.46, .74), (.34, .62), (.10, .28), (-.16, .10), (-.42, .20), (-.70, .02), (-1.2, .16)], .10, .07, '#13565A', '#178072', .26)
    capa([(-1.2, -1.2), (1.2, -1.2), (1.2, -.18), (.80, .16), (.52, .20), (.20, -.02), (-.10, .04), (-.52, -.26), (-.86, -.12), (-1.2, -.22)], .16, .08, '#0B3A42', '#0E5652', .22, .10)
    capa([(-1.2, -1.2), (1.2, -1.2), (1.2, -.70), (.70, -.50), (.2, -.66), (-.4, -.52), (-1.2, -.74)], .23, .08, '#08242F', '#0A3C42', .20, .14)
    # la carretera sube en dos curvas y se pierde detras del cerro
    eje = [tuple(p.xy) for p in suave([(-.30, -1.15, 0), (-.16, -.84, 0), (.28, -.62, 0), (.56, -.40, 0), (.34, -.20, 0), (-.06, -.10, 0), (-.12, .06, 0), (.10, .17, 0), (.34, .22, 0)], 9)]; an = lambda t: .215 * (1 - t) ** 1.25 + .034
    dentro(placa(antih(cinta_pts(eje, lambda t: an(t) + .030 * (1.2 - t))), .10, .012, im('bordillo', '#B9D8C8', 0, .5, .3, '#5FC7A4', .30), M @ T(0, 0, .235)), moldes(.15)); dentro(placa(antih(cinta_pts(eje, an)), .115, .008, im('asfalto t', '#1A2036', 0, .42, .6, '#22406A', .16), M @ T(0, 0, .235)), moldes(.15))
    ra = im('raya t', '#FFD24A', 0, .4, .4, '#FFB020', 1.1, 0); L = len(eje) - 1
    for i in range(1, 12):
        a, b = 1 - (1 - (i + .12) / 12.5) ** 1.35, 1 - (1 - (i + .62) / 12.5) ** 1.35; seg = [eje[min(L, round(F2.mezcla(a, b, j / 4) * L))] for j in range(5)]; seg = [p for p, q in zip(seg, seg[1:] + [None]) if p != q]
        if len(seg) > 1 and math.hypot(*seg[0]) < .93: placa(antih(cinta_pts(seg, lambda t, a=a: an(a) * .085)), .13, .002, ra, M @ T(0, 0, .235), 2)
    # el bus que nadie espera: casi una silueta, con los dos faros encendidos
    nb = vaho('neblina', _nie_tex(), .9)
    for x, y, w, h, z in ((-.42, .02, 1.05, .34, .196), (.46, .10, .90, .26, .198), (-.52, -.44, .95, .34, .325), (.55, -.62, .70, .22, .325)): plano(nb, w, h, M @ T(x, y, z))
    Mb = M @ T(.335, -.370, .38) @ S(1.26); bu = im('bus sombra', '#0E2136', .2, .30, .8, '#123C56', .16); placa(redondea([(-.185, -.17), (.185, -.17), (.185, .20), (-.185, .20)], .065, 8), .20, .035, bu, Mb @ T(0, 0, -.08)); placa(redondea([(-.145, .035), (.145, .035), (.132, .140), (-.132, .140)], .025), .02, .006, im('parabrisas', '#12443F', 0, .10, 1, '#1E8A6C', .35), Mb @ T(0, 0, .115)); placa([(-.006, .035), (.006, .035), (.006, .140), (-.006, .140)], .03, .004, bu, Mb @ T(0, 0, .115))
    for k in range(4): placa(redondea([(-.060, -.125 + .030 * k), (.060, -.125 + .030 * k), (.060, -.110 + .030 * k), (-.060, -.110 + .030 * k)], .006), .02, .004, im('parrilla', '#5C7C94', .8, .3, .4, '#1C4A60', .1), Mb @ T(0, 0, .112))
    placa(redondea([(-.195, -.185), (.195, -.185), (.195, -.150), (-.195, -.150)], .015), .05, .012, im('parrilla'), Mb @ T(0, 0, .10)); placa(redondea([(-.075, .158), (.075, .158), (.075, .188), (-.075, .188)], .012), .02, .005, im('letrero t', '#FFC23A', 0, .4, 0, '#FFB020', 1.6, 0), Mb @ T(0, 0, .112))
    fa = im('faro t', '#FFFFFF', 0, .3, 0, '#FFDC78', 4.5, 0); hz = vaho('haz', _haz_tex(), 1.5)
    for s in (-1, 1): malla(esfera(.052, 32, (1, 1, .55)), fa, Mb @ T(s * .120, -.065, .130)); plano(hz, .46, .62, Mb @ T(s * .120, -.065, .165) @ R('Z', -20 + s * 13) @ T(0, -.31, 0))
    # arbol seco por delante del aro y la placa de la curva
    ma = im('madera seca', '#3A2B3E', 0, .6, .3, '#5A4A8A', .16)
    def rama(p, r0, r1): q = suave([(x, y, z) for x, y, z in p], 6); tubo(q, r0, ma, M, 12, False, [1 - (1 - r1 / r0) * i / (len(q) - 1) for i in range(len(q))])
    rama([(-.98, -.98, .34), (-.93, -.50, .37), (-.99, -.05, .38), (-.90, .40, .38), (-.95, .78, .36)], .080, .016); rama([(-.96, -.16, .38), (-.74, .10, .42), (-.60, .16, .42), (-.46, .34, .41)], .044, .012); rama([(-.70, .12, .42), (-.62, .34, .42)], .026, .009); rama([(-.93, .28, .38), (-1.12, .52, .40), (-1.14, .72, .38)], .036, .011); rama([(-.92, .46, .38), (-.72, .66, .40), (-.66, .84, .38)], .032, .010); rama([(-.96, -.42, .37), (-1.14, -.22, .40), (-1.22, -.04, .38)], .038, .011)
    Mp = M @ T(.47, -.93, .44) @ R('Z', 6); placa(redondea([(-.36, -.235), (.36, -.235), (.36, .235), (-.36, .235)], .075, 8), .11, .03, im('placa', '#FFC22E', .0, .30, .8, '#FF9A10', .22), Mp); placa([redondea([(-.325, -.20), (.325, -.20), (.325, .20), (-.325, .20)], .055, 8), redondea([(-.300, -.175), (.300, -.175), (.300, .175), (-.300, .175)], .04, 8)[::-1]], .03, .006, im('tinta', '#1A1C30', 0, .4, .5), Mp @ T(0, 0, .100)); texto('32', .27, .06, .012, im('tinta'), Mp @ T(0, 0, .095), .40)
    return dict(az=-9, el=5, halo=('#FFD067', 24, .50), llenado=.90)

# ------------------------------------------------------------------ copa del ranking
def Ranking():
    cu = im('oro claro', '#FFD04A', .80, .20, .5, '#FFA010', .16); per = [(0, .78), (.10, .78), (.13, .84), (.30, .98), (.50, 1.22), (.60, 1.52), (.62, 1.84), (.66, 1.90), (.67, 1.95), (.63, 1.97), (.58, 1.93), (.55, 1.60), (.30, 1.20), (0, 1.12)]; malla(bm_torno(per, 72), cu, None, ang=60)
    malla(bm_torno([(0, .34), (.36, .34), (.38, .38), (.34, .43), (.17, .50), (.10, .60), (.135, .68), (.10, .76), (.16, .80)], 56), oro(), None, ang=60)
    for s in (-1, 1): tubo(suave([(s * .57, 0, 1.78), (s * .84, 0, 1.86), (s * 1.02, 0, 1.64), (s * .94, 0, 1.32), (s * .70, 0, 1.16), (s * .44, 0, 1.13)], 8), .070, cu, None, 16)
    for i in range(15): t = (i + .5) / 15; q = .46 * math.sqrt(t); a = i * 2.4; malla(esfera(.155, 28), im('cereza', '#E3141C', 0, .16, 1, '#B00008', .22, .55, sub=.12), T(q * math.cos(a), q * math.sin(a), 2.08 - .20 * t))        # la copa va llena de cerezas de cafe
    for a, l in ((-40, .50), (40, .46), (0, .40)): hoja(T(.02 * a / 40, .10, 2.12) @ Vf @ R('Z', -a), l, .25, 10, .25, 1)
    grano(orov(), T(0, -.585, 1.52) @ R('X', 82) @ R('Z', -24), .62, .13)                                # grano en relieve
    ma = im('viga', '#7A4522', 0, .5, .3, None, .08, .8); malla(bm_caja(1.00, .80, .36), ma, T(0, 0, .16), .05, 4); caja(1.14, .92, .10, .04, oro(), T(0, 0, .00)); placa(redondea([(-.27, -.12), (.27, -.12), (.27, .12), (-.27, .12)], .05), .04, .012, cu, T(0, -.40, .18) @ Vf); texto('1', .19, .05, .010, im('tinta', '#1A1C30', 0, .4, .5), T(0, -.43, .18) @ Vf)
    for s in (-1, 1):                                                                                  # laurel de hojas de cafeto
        P = suave([(s * .56, -.16, .16), (s * .98, -.12, .34), (s * 1.24, -.06, .80), (s * 1.26, -.02, 1.28)], 6); tubo(P, .030, im('rama', '#7A4A26', 0, .6, .2), None, 10, False, [1.2 - .7 * i / (len(P) - 1) for i in range(len(P))])
        for i, (t, L) in enumerate(((.16, .40), (.36, .46), (.56, .48), (.76, .46), (.96, .42))):
            k = min(len(P) - 2, int(t * (len(P) - 1))); p = P[k]; d = P[k + 1] - P[k]; base = math.degrees(math.atan2(d.z, d.x)) - 90; hoja(T(*p) @ Vf @ R('Z', base - 40), L, .23, 8, .2, i); hoja(T(*p) @ Vf @ R('Z', base + 40), L * .88, .21, 8, .2, i + 3)
    return dict(az=-13, el=9)

# ------------------------------------------------------------------ hoja de cuaderno
def Hoja():
    tx = im('hoja vieja', '#FFFFFF', 0, .7, .15, None, .22, .5, 'HojaCuaderno_C.png'); n, m, W, H = 26, 34, 1.62, 2.06; bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); V = []
    d1 = lambda u, v: max(0, (u - .62) + (v - .70)); d2 = lambda u, v: max(0, (.20 - u) + (.16 - v))
    z = lambda u, v: .05 * math.sin(v * 7 + u * 2) + .07 * math.sin(u * 5 - 1) + 1.5 * d1(u, v) ** 1.7 + 1.5 * d2(u, v) ** 1.6 + .030 * F2.ruidof(u * 5, v * 6, 1)
    for j in range(m + 1):
        fila = []
        for i in range(n + 1): u, v = i / n, j / m; a, b = d1(u, v), d2(u, v); e = .016 * F2.ruidof(u * 14, v * 14, 7); k = .4 * b ** 1.5 - .42 * a ** 1.5; fila.append(bm.verts.new(((u - .5) * W + k + (e if i in (0, n) else 0), (v - .5) * H + k + (e if j in (0, m) else 0), z(u, v))))
        V.append(fila)
    for j in range(m):
        for i in range(n):
            f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[luv].uv = (.02 + .96 * a / n, .02 + .96 * b / m)
    o = malla(bm, tx, Vf @ R('Z', 11), ang=180); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .028; b = o.modifiers.new('s', 'SUBSURF'); b.levels = b.render_levels = 1; return dict(az=-12, el=7, halo=('#FFD98A', 22, .34), llenado=.88)

# ------------------------------------------------------------------ flechas
def Repetir():
    m = im('cielo', CIELO, .0, .25, .9, '#1B74E0', .20); puf(flecha(.86, .200, 58, 352, .44, .62), .48, m, Vf); placa(circulo(.50), .12, .05, marino(), Vf @ T(0, 0, .10)); b = im('blanco', '#FFFFFF', 0, .25, .8, '#FFF3DA', .25); placa([circulo(.52), circulo(.45)[::-1]], .16, .02, b, Vf @ T(0, 0, .10))
    placa(redondea([(-.045, -.045), (.045, -.045), (.045, .33), (-.045, .33)], .04), .08, .02, b, Vf @ T(0, 0, .20)); placa(redondea([(-.04, -.04), (.04, -.04), (.04, .24), (-.04, .24)], .035), .08, .02, b, Vf @ T(0, 0, .20) @ R('Z', 90)); malla(esfera(.065), oro(), Vf @ T(0, 0, .30)); return dict(az=-13, el=9)
def _giro(s):
    def f():
        m = im('menta', MENTA, .0, .25, .9, '#0FA860', .20); pts = flecha(.96, .200, 196, 14, .46, .64)
        if s < 0: pts = [(-x, y) for x, y in pts][::-1]
        puf(pts, .46, m, Vf, .018, 46); losita(Vf @ T(0, -.24, -.02) @ (R('Z', 0) if s > 0 else R('Z', 90)), 1.14, .32); return dict(az=-12 if s > 0 else 12, el=9)
    f.__name__ = 'GiroDer' if s > 0 else 'GiroIzq'; return f
def Deslizar():
    m = im('menta', MENTA, .0, .25, .9, '#0FA860', .20); M = R('X', 62); losita(M @ T(-.62, 0, 0), 1.16, .34); h = im('hueco losa', '#5FE6AE', 0, .5, .2, '#2FCF90', .55); a = .56
    for lado in range(4):                                                                                  # el hueco a donde llega: borde a trazos
        for k in range(4): x = -a + (k + .5) * 2 * a / 4; placa(redondea([(x - .10, -.035), (x + .10, -.035), (x + .10, .035), (x - .10, .035)], .03), .06, .02, h, M @ T(.74, 0, 0) @ R('Z', 90 * lado) @ T(0, -a, 0))
    f = redondea([(-.62, -.17), (.10, -.17), (.10, -.42), (.64, 0), (.10, .42), (.10, .17), (-.62, .17)], [.08, .03, .09, .12, .09, .03, .08]); puf(f, .36, m, M @ T(.42, -.04, .36), .018, 40); return dict(az=-10, el=8)

# ------------------------------------------------------------------ morral de ayudas
def Morral():
    lo = im('lona', '#E0463A', 0, .5, .35, '#A01818', .12, .8); lo2 = im('lona oscura', '#B12A26', 0, .5, .35, '#7A0F10', .12, .8); cu = im('cuero', '#8A5226', 0, .5, .4, None, .08, .8); tu = im('turquesa', '#23A89F', 0, .4, .5, '#0E7A78', .16)
    def bulto(w, d, h, M, mat, b): malla(bm_caja(w, d, h, b, 5), mat, M, ang=180, sub=1)
    bulto(1.42, .86, 1.50, T(0, 0, .78), lo, .24); bulto(.94, .36, .66, T(0, -.50, .46), lo2, .12); [bulto(.30, .52, .62, T(s * .80, -.02, .48), lo2, .11) for s in (-1, 1)]
    bulto(1.50, .98, .46, T(0, -.04, 1.40), lo2, .16); bulto(.98, .12, .20, T(0, -.69, .72), lo, .05)
    for s in (-1, 1): tubo(suave([(s * .34, -.50, 1.42), (s * .34, -.575, 1.26), (s * .34, -.66, 1.02), (s * .34, -.72, .70)], 6), .055, cu, None, 12); placa([redondea([(-.11, -.10), (.11, -.10), (.11, .10), (-.11, .10)], .04), redondea([(-.06, -.05), (.06, -.05), (.06, .05), (-.06, .05)], .02)[::-1]], .05, .016, oro(), T(s * .34, -.70, .86) @ R('X', 84))
    malla(bm_cilindro(.20, .20, 1.50, 40, .05, 4), tu, T(0, .04, 1.74) @ R('Y', 90), ang=60); [malla(bm_tubo([(x, .04 + .205 * math.cos(a), 1.74 + .205 * math.sin(a)) for a in (2 * math.pi * i / 40 for i in range(40))], .035, 10, cerrado=True), cu) for x in (-.40, .40)]
    # de arriba asoman las ayudas: giros, pista y deshacer
    v = im('bombillo', '#FFE070', 0, .12, 1, '#FFB81E', 1.5, 0); Mb = T(.02, .22, 1.78) @ S(.50); per = suave([(.30, 0, .0), (.33, 0, .16), (.48, 0, .40), (.67, 0, .72), (.72, 0, 1.02), (.60, 0, 1.36), (.33, 0, 1.60), (.0, 0, 1.68)], 6); malla(bm_torno([(max(0, q.x) if i < len(per) - 1 else 0, q.z) for i, q in enumerate(per)], 56), v, Mb, ang=180)
    puf(flecha(.80, .225, 112, -178, .47, .66), .50, im('amarillo', '#FFC22E', .0, .25, .9, '#FF9A10', .16), T(-.66, .20, 2.10) @ R('Y', -8) @ Vf @ S(.48), .022, 40)
    puf(redondea([(-.72, 0), (0, -.50), (0, -.215), (.72, -.215), (.72, .215), (0, .215), (0, .50)], [.10, .10, .02, .12, .12, .02, .10]), .50, im('cielo', CIELO, .0, .25, .9, '#1B74E0', .20), T(.62, .22, 2.10) @ R('Y', 108) @ Vf @ S(.50), .022, 40)
    return dict(az=-17, el=10, halo=('#FFC84A', 18, .25), llenado=.92)

# ------------------------------------------------------------------ peaje
def Peaje():
    cr, tu, ro, bl = im('muro', '#FFEBCB', 0, .6, .2, '#FFC27A', .16), im('puerta', TURQ, 0, .35, .6), im('rojo peaje', '#F0352E', 0, .28, .8, '#B00C0C', .20), im('blanco', '#FFFFFF', 0, .25, .8, '#FFF3DA', .25); lu = luz(); M = T(-.62, .20, 0)
    caja(1.16, 1.06, .14, .05, im('piso', '#C9B8A8', 0, .6, .2), M @ T(0, 0, .02)); caja(.92, .82, .62, .05, tu, M @ T(0, 0, .38)); caja(1.0, .90, .09, .03, cr, M @ T(0, 0, .70)); caja(.78, .68, .60, .02, lu, M @ T(0, 0, 1.0))
    for a in (-1, 1):
        for b in (-1, 1): caja(.11, .11, .70, .03, cr, M @ T(a * .40, b * .35, 1.02))
    caja(.07, .07, .62, .02, cr, M @ T(0, -.36, 1.02)); caja(.95, .85, .12, .03, cr, M @ T(0, 0, 1.38)); p = Pieza('t'); F2.DET = 2
    for s in (-1, 1): F2.tejado(p, (-.68 * s, -.62 * s, 1.38), (.68 * s, -.62 * s, 1.38), (-.68 * s, 0, 1.82), (.68 * s, 0, 1.82), .17, .24, 3 + s, t0=.80)
    F2.cumbrera(p, (-.70, 0, 1.86), (.70, 0, 1.86), .095, .22); F2.DET = 1; q = p.objeto(50); q.matrix_world = M; q.data.materials.clear(); q.data.materials.append(im('teja', '#FF7A5C', 0, .45, .35, None, .12, .85, 'Teja_C.png', .5))
    # talanquera: poste, contrapeso y barra de rayas a medio abrir
    caja(.34, .34, .86, .06, im('amarillo', '#FFC22E', .0, .25, .9, '#FF9A10', .16), T(-.28, -.62, .42)); malla(bm_cilindro(.15, .15, .30, 36, .03, 3), oro(), T(-.28, -.82, .72) @ R('X', 90)); B = T(-.28, -.82, .72) @ R('Y', -40); L = 1.62; n = 6
    for i in range(n): caja(L / n + .004, .12, .24, .03 if i in (0, n - 1) else .012, ro if i % 2 == 0 else bl, B @ T(.06 + L / n * (i + .5), 0, 0))
    caja(.34, .18, .32, .05, im('hierro', '#3E4C6E', .80, .32, .5, '#274A7A', .22), B @ T(-.26, 0, 0)); moneda(B @ T(.95, -.09, 0) @ R('Y', 40) @ Vf @ T(0, 0, .06), .34, .12)
    return dict(az=-15, el=10)

# ------------------------------------------------------------------ pasajeros
def Gente():
    ojo = im('tinta', '#1A1C30', 0, .25, .8)
    def tornea(per, n): q = suave([(r, 0, z) for r, z in per], 6); return bm_torno([(max(0, p.x) if 0 < i < len(q) - 1 else per[0 if i == 0 else -1][0], p.z) for i, p in enumerate(q)], n)
    def busto(M, piel, ropa, boca=True):
        pi = im('piel' + piel, piel, 0, .45, .35, piel, .10, .7, sub=.08); malla(tornea([(0, -.02), (.49, -.02), (.555, .03), (.565, .14), (.55, .30), (.46, .56), (.30, .70), (.14, .77), (0, .78)], 72), ropa, M @ S(1, .78, 1), ang=180); malla(esfera(.40, 56, (1, .94, .97)), pi, M @ T(0, -.03, 1.08), ang=180)
        for s in (-1, 1): malla(esfera(.050, 24, (1, .5, 1.3)), ojo, M @ T(s * .145, -.392, 1.10)); malla(esfera(.016, 12), im('brillo', '#FFFFFF', 0, .2, 0, '#FFFFFF', 1.2, 0), M @ T(s * .145 - .018, -.425, 1.135)); malla(esfera(.075, 24, (1, .25, .75)), im('cachete' + piel, '#F28A6A', 0, .5, .2, '#E06040', .12), M @ T(s * .235, -.335, .985))
        if boca: tubo(suave([(-.075, -.395, .968), (0, -.402, .938), (.075, -.395, .968)], 5), .016, im('boca', '#7A2A22', 0, .5, .2), M, 8)
        return M @ T(0, -.03, 1.08)
    ne = im('pelo negro', '#1E1A26', 0, .35, .6); ca = im('pelo castano', '#5A3218', 0, .4, .5)
    def pelo(H, mat, fr=.18, bajo=-.20):
        bm = esfera(.425, 64, (1, .96, .99)); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (lambda c: (c.y < -.05 and c.z < fr - .3 * abs(c.x)) or c.z < bajo)(f.calc_center_median())], context='FACES'); o = malla(bm, mat, H, ang=180); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .05; s.offset = 0
    # atras: senora y nino; adelante: campesino con ruana y sombrero
    H = busto(T(-.66, .34, .16), '#C98A5A', im('vestido', '#1FB0A4', 0, .5, .3, '#0E7A78', .14)); pelo(H, ne); malla(esfera(.20, 40), ne, H @ T(0, .06, .50)); malla(esfera(.085, 24), im('flor', '#FF4FB0', 0, .45, .3, '#E0208A', .25), H @ T(-.30, -.22, .30))
    H = busto(T(.66, .34, .02), '#F0B98C', im('amarillo', '#FFC22E', .0, .25, .9, '#FF9A10', .16)); go = im('gorra', '#2F6FE0', 0, .4, .5, '#1438A0', .16); pelo(H, ca, .10); bm = esfera(.455, 56, (1, .97, .95)); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < .13], context='FACES'); malla(bm, go, H @ R('X', -8), ang=180); malla(bm_torno([(0, .0), (.30, .0), (.315, .02), (.30, .045), (0, .06)], 40), go, H @ T(0, -.40, .155) @ R('X', 8) @ S(1, .85, 1), ang=50); malla(esfera(.05), go, H @ T(0, .07, .445))
    ru = im('ruana roja', '#D8342C', 0, .6, .2, '#8E1010', .14, .7); H = busto(T(0, -.30, 0) @ S(1.08), '#B9794A', ru, False); bl = im('lana crema', '#FFE8BE', 0, .6, .2, '#FFC27A', .12)
    for z, r in ((.30, .566), (.42, .532)): malla(bm_tubo([(r * math.cos(a), r * .78 * math.sin(a), z) for a in (2 * math.pi * i / 64 for i in range(64))], .020, 8, cerrado=True), bl, T(0, -.30, 0) @ S(1.08))
    pelo(H, ne, .10); [tubo(suave([(s * .01, -.415, -.055), (s * .09, -.420, -.045), (s * .17, -.385, -.085)], 5), .030, ne, H, 10) for s in (-1, 1)]
    pa = im('paja', '#F6DC9A', 0, .6, .2, '#E8A840', .14, .7); Ms = H @ T(0, .07, .22) @ R('X', -13); malla(tornea([(.36, -.01), (.66, -.04), (.745, .02), (.74, .05), (.66, .02), (.38, .05)], 72), pa, Ms, ang=180); malla(bm_torno([(.39, .03), (.385, .13), (.37, .14)], 64), ojo, Ms, ang=180); malla(tornea([(.372, .12), (.355, .26), (.30, .355), (.20, .365), (.10, .34), (0, .325)], 72), pa, Ms, ang=180)
    return dict(az=-6, el=8)

I.GRANDES['Curva32'] = 1024
NUEVOS = (Curva32, Ranking, Hoja, Repetir, Morral, Peaje, _giro(-1), _giro(1), Deslizar, Gente); I.ICONOS.update({f.__name__: f for f in NUEVOS})
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; m = 96
    if arg and arg[-1].isdigit(): m = int(arg.pop())
    for f in NUEVOS:
        if not arg or f.__name__ in arg: I.hace(f.__name__, m)
    I.hoja_contacto()
