# -*- coding: utf-8 -*-
"""Icono de la app (1024x1024, sin transparencia): noche de montana, escudo RUTA 13 y la trompa del bus con los faros encendidos."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_iconos import *
from r13_texturas import sm, mez, ruido
MARCA = ARTE + '/Marca'
def noche(n):
    """cielo azul marino con luna detras del escudo, niebla y cuatro filas de montanas"""
    y, x = np.mgrid[0:n, 0:n] / n; C_ = lambda h: np.broadcast_to(hexa(h), (n, n, 3)); c = mez(C_('#0A1B4A').copy(), C_('#1D4FA8'), sm(.02, .62, y)); d = np.hypot(x - .5, y - .36); c = mez(c, C_('#3F86E8'), sm(.62, .10, d) * .75); rng = np.random.default_rng(7)
    for _ in range(46): a, b = rng.random(2); r = rng.uniform(.0012, .0034); c = mez(c, C_('#FFFFFF'), sm(r * 1.6, r * .5, np.hypot(x - a, y - b * .42)) * .9)
    per = lambda f, p, s: sum(np.sin(x * f * k + p * k) / k ** 1.1 for k in (1, 2, 3, 5, 8)) * s
    for h, b, f, p, s, nieb in (('#2C5FA8', .50, 5.2, 1.1, .055, .5), ('#1E4A86', .585, 6.3, 3.0, .050, .45), ('#15405F', .67, 7.1, .5, .045, .35), ('#0F3B3E', .76, 8.0, 4.1, .035, .0)):
        m = y - (b - per(f, p, s)); c = mez(c, C_(h), sm(-.0015, .0015, m)); c = mez(c, C_('#7FB2F0'), sm(.16, .0, np.abs(m - .10)) * (m > 0) * nieb * .6)
    return c
def app(n=1024):
    k = 2; N = n * k; f = noche(N)
    # capa 1: el bus de frente, cortado por abajo
    limpiar(); s = bpy.context.scene; s.render.resolution_percentage = 100; trae('R13_BusFino', sin=('Contacto', 'Equipaje')); faros_vidrio(); d = bpy.data.cameras.new('c'); cam = une(bpy.data.objects.new('c', d)); s.camera = cam; p = Vector((0, 2.2, .46)); cam.matrix_world = Matrix.Translation(p) @ (p - Vector((0, .45, .345))).to_track_quat('Z', 'Y').to_matrix().to_4x4(); d.sensor_width = 36; d.lens = 36 * 1.76 / .520; d.shift_y = .052
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .42, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .28
    for q, e, col, t in (((-1.3, 1.7, 1.5), 25, (1, .86, .62), .8), ((1.4, 1.5, .9), 5, (1, .72, .45), .6), ((-1.0, .25, 1.2), 22, (.35, .60, 1), .5), ((1.0, .25, 1.2), 30, (.35, .60, 1), .5), ((0, 1.6, -.3), 1.5, (1, .75, .45), .8)): L = bpy.data.lights.new('a', 'AREA'); L.energy = e; L.color = col; L.size = t; o = une(bpy.data.objects.new('a', L)); q = Vector(q); o.matrix_world = Matrix.Translation(q) @ (q - Vector((0, .45, .3))).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    s.render.resolution_x = s.render.resolution_y = N; s.cycles.max_bounces = 5; render(TMP + '_bus.png', 'CYCLES', 96, True); b = leer_png(TMP + '_bus.png'); al = b[..., 3:]; cb = np.clip(b[..., :3], 0, 1)
    e2 = np.clip(borron(np.clip(al[..., 0] - np.roll(al[..., 0], 8, 0), 0, 1), 3), 0, 1)[..., None]; cb = 1 - (1 - cb) * (1 - e2 * np.array([.55, .80, 1]) * .8 * al); g_ = cb.mean(-1, keepdims=True); cb = np.clip(g_ + (cb - g_) * 1.15, 0, 1); im_ = f * (1 - al) + cb * al
    # faros: resplandor
    br = np.clip((cb @ np.array([.4, .5, .1]) - .80) / .2, 0, 1) * al[..., 0]; y, x = np.mgrid[0:N, 0:N] / N; br *= y > .62
    for r, q, col in ((16, .70, '#FFF2C8'), (60, .80, '#FFC860'), (170, .60, '#FF9A30')): g = borron(br, r); g = np.clip(g / max(g.max(), 1e-5), 0, 1) * q * (1 if r < 100 else .75); im_ = 1 - (1 - im_) * (1 - g[..., None] * hexa(col))
    # capa 2: escudo con sombra de luz
    limpiar(); s = bpy.context.scene; s.render.resolution_percentage = 100; kw = Escudo(); kw.update(az=0, el=4, llenado=.96); estudio(**kw); s.render.resolution_x = s.render.resolution_y = 1536; render(TMP + '_esc.png', 'CYCLES', 96, True); acaba(TMP + '_esc.png', TMP + '_esc2.png', None, 768); e = leer_png(TMP + '_esc2.png'); lado = int(N * .660); ii = (np.arange(lado) + .5) / lado * 768 - .5; i0 = np.clip(np.floor(ii).astype(int), 0, 766); t = (ii - i0)[:, None, None]; e = np.dstack([e[..., :3] * e[..., 3:], e[..., 3]]); e = e[i0] * (1 - t) + e[i0 + 1] * t; t = (ii - i0)[None, :, None]; e = e[:, i0] * (1 - t) + e[:, i0 + 1] * t
    x0 = (N - lado) // 2; y0 = int(N * .022); a_ = np.zeros((N, N)); a_[y0:y0 + lado, x0:x0 + lado] = e[..., 3]; g = np.clip(borron(a_, 46), 0, 1)[..., None]; im_ = 1 - (1 - im_) * (1 - g * hexa('#5FA8FF') * .45); z = im_[y0:y0 + lado, x0:x0 + lado]; im_[y0:y0 + lado, x0:x0 + lado] = z * (1 - e[..., 3:]) + e[..., :3]
    im_ = np.clip(im_, 0, 1).reshape(n, k, n, k, 3).mean((1, 3)); os.makedirs(MARCA, exist_ok=True); guardar_png(MARCA + '/Icono_App_1024.png', im_)
    red = lambda m: im_[:n // (n // m) * (n // m), :n // (n // m) * (n // m)].reshape(m, n // m, m, n // m, 3).mean((1, 3)) if n % m == 0 else None
    H = np.broadcast_to(hexa('#0B1C44'), (560, 760, 3)).copy(); H[24:536, 24:536] = red(512); H[24:152, 570:698] = red(128); H[190:254, 570:634] = red(64); H[290:322, 570:602] = red(32); guardar_png(RENDERS + '/muestra_icono_app.png', H); print('R13 icono app', im_.shape, flush=True)
if __name__ == '__main__': app()
