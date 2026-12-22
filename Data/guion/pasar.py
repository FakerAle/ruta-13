#!/usr/bin/env python3
"""
Pasa el guion (historia_1..4.txt, curva32.txt, curva32_vuelta.txt y futuro.txt, en español) a radio.json y textos.json, con sus traducciones.

    python3 Data/guion/pasar.py            comprueba y escribe
    python3 Data/guion/pasar.py --mirar    solo comprueba

Se puede repetir las veces que haga falta: quita lo que puso la vez anterior (los mensajes de radio.json con «de») y lo
vuelve a poner; lo escrito a mano no lo toca. Las traducciones están en traducciones.txt, una ficha por clave con el
español del que salieron. Si en el guion cambia o aparece una frase, este programa deja su ficha marcada con REVISAR
y no escribe nada en el juego hasta que se traduzca y se borre la marca.
"""
import json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, '..', '..', 'Assets', 'Ruta13', 'Resources', 'Datos')
ARCHIVOS = ['historia_1.txt', 'historia_2.txt', 'historia_3.txt', 'historia_4.txt', 'curva32.txt', 'curva32_vuelta.txt', 'futuro.txt']
FICHAS = os.path.join(AQUI, 'traducciones.txt')
VOCES = {'hermana', 'tu', 'canal', 'efrain', 'nubia', 'anselmo', 'alma', 'papa', 'ines', 'voz', 'diario', 'tuerca'}

# Lo que se oye alrededor de la voz en cada llamada (SenalDeRadio.cs). Las que no están van con las cuerdas solas.
SENALES = {
    'N131': 'cuerdas_claras', 'N148': 'casete', 'N165': 'pulso', 'N182': 'rio', 'N216': 'casete', 'N233': 'tiple_lluvia',
    'N250': 'motor', 'N267': 'campana', 'N284': 'cuerdas_claras', 'N300': 'mar',
    'N301': 'bajo', 'N341': 'cuerdas_claras', 'N361': 'campana', 'N401': 'cuerdas_claras', 'N441': 'motor_silencio',
    'N481': 'motor', 'N521': 'campana', 'N581': 'cuerdas_claras', 'N621': 'pulso', 'N661': 'bajo', 'N681': 'viento', 'N700': 'pulso',
    'N701': 'bajo', 'N721': 'campana', 'N741': 'viento', 'N761': 'cuerdas_claras', 'N781': 'viento', 'N801': 'motor',
    'N821': 'bajo', 'N861': 'cruce', 'N881': 'viento', 'N901': 'dos_campanas', 'N921': 'cuerdas_claras', 'N961': 'campana',
    'N981': 'bajo', 'N1000': 'llamada',
    'T001': 'nocturno', 'T011': 'nocturno', 'T021': 'nocturno', 'T031': 'nocturno', 'T041': 'nocturno', 'T051': 'nocturno',
    'T061': 'nocturno', 'T071': 'nocturno', 'T081': 'nocturno', 'T091': 'nocturno', 'T100': 'trece',
    'T101': 'vuelta', 'T111': 'vuelta', 'T121': 'vuelta', 'T131': 'vuelta', 'T141': 'vuelta', 'T150': 'trece',
    'F001': 'hueco', 'F011': 'futuro', 'F021': 'futuro', 'F031': 'futuro', 'F041': 'futuro', 'F051': 'futuro',
    'F061': 'futuro', 'F071': 'hueco', 'F081': 'futuro', 'F091': 'hueco', 'F100': 'llamada',
}


def capitulo(nivel):
    n = int(nivel[1:])
    if nivel[0] in 'TF': return (n + 9) // 10
    if n <= 130: return (n + 12) // 13
    if n <= 300: return 10 + (n - 130 + 16) // 17
    return 20 + (n - 300 + 19) // 20


def orden(m):
    return ('NTF'.index(m['nivel'][0]), int(m['nivel'][1:]), m['momento'] == 'llegada')


def leer_guion(ocupados):
    """Textos [(clave, español)] en el orden del guion y mensajes de radio."""
    textos, mensajes, ids, m = [], [], set(ocupados), None

    def error(porque): sys.exit('%s:%d: %s' % (archivo, i, porque))

    for archivo in ARCHIVOS:
        for i, linea in enumerate(open(os.path.join(AQUI, archivo), encoding='utf-8'), 1):
            l = linea.strip()
            if not l or l.startswith('#'): continue
            if l.startswith('@'):
                x = re.fullmatch(r'@([NTF]\d{3,4}) (entrada|llegada) (?:(suelta)|«(.+)»)', l)
                if not x: error('cabecera que no entiendo')
                nivel, momento, suelta, titulo = x.groups()
                id = nivel.lower()
                if id in ids: id += 'f'  # la entrada y la llegada del mismo nivel
                if id in ids: error('ya hay un mensaje ahí')
                ids.add(id)
                m = {'id': id, 'capitulo': capitulo(nivel), 'nivel': nivel, 'momento': momento}
                if suelta: m['suelta'] = True
                elif nivel in SENALES: m['senal'] = SENALES[nivel]
                m['frases'] = []
                m['de'] = archivo[:-4]
                mensajes.append(m)
                if titulo: textos.append(('radio.%s.titulo' % id, titulo))
                continue
            if l.startswith('='):
                clave, t = re.fullmatch(r'= ([\w.]+): (.+)', l).groups()
                textos.append((clave, t)); m = None
                continue
            x = re.fullmatch(r'(capitulo|curva|futuro|postal)\.(\w+): (.+?) \| (.+)', l)
            if x:
                que, cual, uno, dos = x.groups()
                a, b = ('titulo', 'texto') if que == 'postal' else ('nombre', 'intro')
                textos += [('%s.%s.%s' % (que, cual, a), uno), ('%s.%s.%s' % (que, cual, b), dos)]; m = None
                continue
            x = re.fullmatch(r'hoja\.(\d+): (.+)', l)
            if x:
                textos.append(('hoja.T%03d.texto' % int(x.group(1)), x.group(2))); m = None
                continue
            x = re.fullmatch(r'registro\.(\d+): (.+?) \| (.+)', l)
            if x:
                n = 'hoja.F%03d.' % int(x.group(1))
                textos += [(n + 'fecha', x.group(2)), (n + 'texto', x.group(3))]; m = None
                continue
            x = re.fullmatch(r'((?:terror|futuro)\.[\w.]+): (.+)', l)
            if x:
                textos.append(x.groups()); m = None
                continue
            x = re.fullmatch(r'(\w+): (.+)', l)
            if not x or x.group(1) not in VOCES or m is None: error('línea que no entiendo')
            if m.get('suelta') and m['frases']: error('una suelta lleva una sola frase')
            clave = 'radio.' + m['id'] + ('' if m.get('suelta') else '.%d' % (len(m['frases']) + 1))
            m['frases'].append({'voz': x.group(1), 'clave': clave, 'origen': 'propuesta'})
            textos.append((clave, x.group(2)))
    claves = [c for c, _ in textos]
    for c in claves:
        if claves.count(c) > 1: sys.exit('dos veces ' + c)
    for x in mensajes:
        if not x['frases']: sys.exit('sin frases: ' + x['id'])
    return textos, mensajes


def leer_fichas():
    r, clave = {}, None
    if os.path.exists(FICHAS):
        for l in open(FICHAS, encoding='utf-8'):
            l = l.rstrip('\n')
            x = re.fullmatch(r'\[([\w.]+)\]( REVISAR)?', l)
            if x: clave = x.group(1); r[clave] = {'revisar': bool(x.group(2))}
            elif re.match(r'(es|en|pt): ?', l): r[clave][l[:2]] = l[4:]
    return r


def escribir_fichas(textos, fichas):
    with open(FICHAS, 'w', encoding='utf-8') as f:
        f.write('# Traducciones del guion. El español lo copia pasar.py del guion: aquí solo se tocan «en» y «pt».\n'
                '# Una ficha con REVISAR cambió en el guion: se corrige la traducción y se borra la palabra.\n')
        for c, _ in textos:
            x = fichas[c]
            f.write('\n[%s]%s\nes: %s\nen: %s\npt: %s\n' % (c, ' REVISAR' if x['revisar'] else '', x['es'], x.get('en', ''), x.get('pt', '')))


def una_por_linea(filas, sangria='  '):
    return ',\n'.join(sangria + json.dumps(x, ensure_ascii=False) for x in filas)


def main():
    ruta_radio, ruta_textos = os.path.join(DATOS, 'radio.json'), os.path.join(DATOS, 'textos.json')
    radio = json.load(open(ruta_radio, encoding='utf-8'))
    juego = json.load(open(ruta_textos, encoding='utf-8'))
    a_mano = [m for m in radio['mensajes'] if 'de' not in m]
    textos, mensajes = leer_guion([m['id'] for m in a_mano])
    momentos = [(m['nivel'], m['momento']) for m in a_mano + mensajes]
    for x in momentos:
        if momentos.count(x) > 1: sys.exit('dos mensajes en ' + ' '.join(x))

    fichas = leer_fichas()
    for c, es in textos:
        x = fichas.setdefault(c, {'revisar': True})
        if x.get('es') != es: x['es'] = es; x['revisar'] = True
        if not x.get('en') or not x.get('pt'): x['revisar'] = True
    faltan = [c for c, _ in textos if fichas[c]['revisar']]
    mirar = '--mirar' in sys.argv
    if not mirar: escribir_fichas(textos, fichas)
    if faltan:
        sys.exit('%d por traducir en traducciones.txt (marcadas con REVISAR): %s' % (len(faltan), ', '.join(faltan[:20])))

    # Lo que puso la vez anterior y ya no está en el guion
    viejas = [f['clave'] for m in radio['mensajes'] if 'de' in m for f in m['frases']] + ['radio.%s.titulo' % m['id'] for m in radio['mensajes'] if 'de' in m]
    for c in viejas:
        if c not in fichas or c not in dict(textos): juego.pop(c, None)
    nuevas = {c: {'es': es, 'en': fichas[c]['en'], 'pt': fichas[c]['pt']} for c, es in textos}

    # Cada familia va detrás de la suya; lo que ya existe se queda en su sitio
    salida = dict(juego)
    for c in nuevas:
        if c in salida: salida[c] = nuevas[c]
    for familia in ('radio.', 'capitulo.', 'curva.', 'futuro.', 'postal.', 'hoja.', 'terror.'):
        faltaban = [c for c in nuevas if c not in salida and c.startswith(familia)]
        claves = list(salida)
        hay = [i for i, c in enumerate(claves) if c.startswith(familia)]
        if familia == 'radio.': hay = [i for i in hay if re.match(r'radio\.(n\d|c\d|llamada|regreso|t\d|f\d)', claves[i])]
        en = hay[-1] + 1 if hay else len(claves)
        orden_final = claves[:en] + faltaban + claves[en:]
        salida = {c: salida.get(c) or nuevas[c] for c in orden_final}
    sobran = [c for c in nuevas if c not in salida]
    if sobran: sys.exit('sin sitio: ' + ', '.join(sobran))

    radio['mensajes'] = sorted(a_mano + mensajes, key=orden)
    print('%d textos y %d mensajes del guion (%d llamadas); en total %d mensajes y %d textos' % (
        len(textos), len(mensajes), sum('suelta' not in m for m in mensajes), len(radio['mensajes']), len(salida)))
    if mirar: return
    cabeza = ',\n'.join('  %s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in radio.items() if k != 'mensajes')
    with open(ruta_radio, 'w', encoding='utf-8') as f:
        f.write('{\n' + cabeza + ',\n  "mensajes": [\n' + una_por_linea(radio['mensajes'], '    ') + '\n  ]\n}\n')
    with open(ruta_textos, 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join('  %s: %s' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)) for k, v in salida.items()) + '\n}\n')
    json.load(open(ruta_radio, encoding='utf-8')); json.load(open(ruta_textos, encoding='utf-8'))


if __name__ == '__main__':
    main()
