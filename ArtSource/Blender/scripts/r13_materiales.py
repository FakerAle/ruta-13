# -*- coding: utf-8 -*-
"""Fichas de material: de aqui salen la vista previa de Blender y Assets/Ruta13/Art/materiales.json."""
NOTA = ("color final = color x textura x AO (color de vertice, valor tal cual 0..1). 'color' en sRGB: con textura es un tinte. "
        "Claves opcionales: relieve = fuerza del normal; transparente = mezcla alfa con el alfa de la textura x 'alfa' "
        "(y x alfa del vertice si alfaVertice); dosCaras = sin descartar caras traseras; texturaEmision = multiplica a 'emision' x 'fuerza'; "
        "doble_cara = lo mismo que dosCaras y emision_textura = 1 si la emision debe multiplicarse por la textura (nombres que lee el importador); brilloEnAlfa = el alfa de la textura de color es el brillo (smoothness) por pixel, se multiplica por 'brillo'; uvCorre = [u,v] por segundo.")

def m(color, metal=0, brillo=.2, emision='#000000', fuerza=0, textura=None, normal=None, mosaico=(1, 1), alfa=1, **k):
    d = dict(color=color, metal=metal, brillo=brillo, emision=emision, fuerza=fuerza, textura=textura or '', normal=normal or '', mosaico=list(mosaico), alfa=alfa)
    d.update(k); return d

MATERIALES = {
 # --- terreno y carretera
 'M_Hierba':        m('#D2D8C4', brillo=.10, textura='Hierba_C.png', normal='Hierba_N.png', relieve=.8),
 'M_HierbaClara':   m('#FFFFFF', brillo=.12, textura='Hierba_C.png', normal='Hierba_N.png', relieve=.8),
 'M_Tierra':        m('#FFFFFF', brillo=.12, textura='Tierra_C.png', normal='Tierra_N.png'),
 'M_Asfalto':       m('#FFFFFF', brillo=.55, textura='Asfalto_C.png', normal='Asfalto_N.png', relieve=.45, brilloEnAlfa=True),
 'M_Bordillo':      m('#FFFFFF', brillo=.30, textura='Bordillo_C.png', normal='Bordillo_N.png'),
 'M_LineaVia':      m('#FFDD8C', brillo=.25, emision='#E8B866', fuerza=.10),
 'M_MarcoDorado':   m('#E2A93B', metal=.75, brillo=.62, emision='#6B3D08', fuerza=.25),
 'M_Concreto':      m('#D8C9B4', brillo=.18, textura='Concreto_C.png', normal='Concreto_N.png'),
 'M_Contacto':      m('#FFFFFF', brillo=0, textura='Contacto_C.png', transparente=True, alfa=.75),
 'M_Agua':          m('#FFFFFF', brillo=.85, textura='Agua_C.png', normal='Agua_N.png', emision='#0E3B52', fuerza=.25, uvCorre=[.12, 0]),
 'M_Piedra':        m('#F6EADF', brillo=.28, textura='Piedra_C.png', normal='Piedra_N.png'),
 'M_Adoquin':       m('#FFFFFF', brillo=.55, textura='Adoquin_C.png', normal='Adoquin_N.png', brilloEnAlfa=True),
 'M_Ladrillo':      m('#FFFFFF', brillo=.40, textura='Ladrillo_C.png', normal='Ladrillo_N.png'),
 'M_Madera':        m('#FFFFFF', brillo=.25, textura='Madera_C.png', normal='Madera_N.png'),
 'M_MaderaOscura':  m('#A08472', brillo=.25, textura='Madera_C.png', normal='Madera_N.png'),
 # --- casa
 'M_Teja':          m('#FFFFFF', brillo=.28, textura='Teja_C.png', normal='Teja_N.png'),
 'M_Pared':         m('#F3E3CC', brillo=.12, textura='Revoque_C.png', normal='Revoque_N.png'),
 'M_ZocaloRojo':    m('#B4452F', brillo=.2, textura='Revoque_C.png', normal='Revoque_N.png'),
 'M_AzulColonial':  m('#1F7D80', brillo=.3),
 'M_VentanaLuz':    m('#FFFFFF', brillo=.5, textura='VentanaLuz_C.png', emision='#FFB65A', fuerza=1.5, texturaEmision='VentanaLuz_C.png'),
 'M_Hierro':        m('#2A2420', metal=.4, brillo=.42),
 'M_FarolLuz':      m('#FFE2A0', brillo=.5, emision='#FFB347', fuerza=3.0),
 # --- plantas
 'M_Hoja':          m('#CFE0B8', brillo=.45, textura='Hoja_C.png', normal='Hoja_N.png', dosCaras=True),
 'M_HojaClara':     m('#FFFFFF', brillo=.40, textura='Hoja_C.png', normal='Hoja_N.png', dosCaras=True),
 'M_Cereza':        m('#D8141B', brillo=.70, emision='#7A0408', fuerza=.30),
 'M_Rama':          m('#6B4A2E', brillo=.15),
 'M_Flor':          m('#FF4FB0', brillo=.2, emision='#A0105E', fuerza=.25, dosCaras=True),
 'M_FlorCentro':    m('#FFD24A', brillo=.2, emision='#B07A10', fuerza=.3),
 'M_Barro':         m('#C5623B', brillo=.25),
 'M_Brizna':        m('#7FA32A', brillo=.15, dosCaras=True),
 # --- bus
 'M_BusAmarillo':   m('#FFB91E', brillo=.66, emision='#5A3200', fuerza=.12),
 'M_BusVerde':      m('#17968F', brillo=.62, emision='#00302E', fuerza=.15),
 'M_BusVidrio':     m('#FFFFFF', brillo=.88, textura='VentanaBus_C.png', emision='#FFB765', fuerza=.75, texturaEmision='VentanaBus_E.png'),
 'M_BusParabrisas': m('#FFFFFF', brillo=.9, textura='Parabrisas_C.png', emision='#FFC27A', fuerza=.5, texturaEmision='Parabrisas_C.png'),
 'M_Cromo':         m('#D9DCE2', metal=.9, brillo=.8, emision='#2A2E38', fuerza=.3),
 'M_Caucho':        m('#23211F', brillo=.22),
 'M_Faro':          m('#FFF3CF', brillo=.8, emision='#FFE3A0', fuerza=4.0),
 'M_FaroRojo':      m('#FF3A22', brillo=.8, emision='#FF2A10', fuerza=2.2),
 'M_FaroNaranja':   m('#FF9A2A', brillo=.8, emision='#FF7A10', fuerza=1.2),
 'M_Letrero13':     m('#FFFFFF', brillo=.4, textura='Letrero13_C.png', emision='#FFFFFF', fuerza=.9, texturaEmision='Letrero13_C.png'),
 'M_Cuero':         m('#FFFFFF', brillo=.42, textura='Cuero_C.png', normal='Cuero_N.png'),
 'M_Costal':        m('#FFFFFF', brillo=.10, textura='Costal_C.png', normal='Costal_N.png'),
 'M_Canasto':       m('#FFFFFF', brillo=.18, textura='Canasto_C.png', normal='Canasto_N.png'),
 # --- marcadores
 'M_PinMenta':      m('#4FDB8E', brillo=.62, emision='#128A4E', fuerza=.22),
 'M_PinOscuro':     m('#12352B', brillo=.5),
 'M_Bandera':       m('#FFFFFF', brillo=.3, textura='Bandera_C.png', emision='#FFFFFF', fuerza=.12, texturaEmision='Bandera_C.png'),
 'M_DiscoParada':   m('#2A1A10', brillo=.45, emision='#5A2A04', fuerza=.25),
 'M_BordeParada':   m('#FFB53A', metal=.4, brillo=.6, emision='#FF9A1E', fuerza=1.3),
 'M_BarreraRoja':   m('#D8412B', brillo=.35),
 'M_BarreraBlanca': m('#F2EADF', brillo=.35),
}
MATERIALES['M_Espuma'] = m('#E6F7FC', brillo=.1, textura='Espuma_C.png', transparente=True, alfa=.42, emision='#5FA7C4', fuerza=.10)
# --- fase 2
MATERIALES.update({
 'M_Cascada':       m('#FFFFFF', brillo=.8, textura='Cascada_C.png', normal='Cascada_N.png', mosaico=(2.2, .8), emision='#2E6E90', fuerza=.35, uvCorre=[0, -.9]),
 'M_TroncoPalma':   m('#FFFFFF', brillo=.15, textura='Palma_C.png', normal='Palma_N.png'),
 'M_HojaPalma':     m('#5E9340', brillo=.38, dosCaras=True),
 'M_Follaje':       m('#FFFFFF', brillo=.28, textura='Follaje_C.png', normal='Follaje_N.png'),
 'M_FollajeClaro':  m('#FFFFFF', brillo=.28, textura='Follaje_C.png', normal='Follaje_N.png', emision='#4C7A14', fuerza=.10),
 'M_HojaCafe':      m('#FFFFFF', brillo=.58, textura='HojaCafe_C.png', normal='HojaCafe_N.png', dosCaras=True),
 'M_LetreroAlta':   m('#FFFFFF', brillo=.5, textura='LetreroAlta_C.png', emision='#FFFFFF', fuerza=1.0, texturaEmision='LetreroAlta_C.png'),
 'M_BusInterior':   m('#FFFFFF', brillo=.90, textura='BusInterior_C.png', emision='#FFD9A0', fuerza=.85, texturaEmision='BusInterior_C.png'),
 'M_BusFrente':     m('#FFFFFF', brillo=.92, textura='BusFrente_C.png', emision='#FFD9A0', fuerza=.80, texturaEmision='BusFrente_C.png'),
 'M_Reloj':         m('#FFF1CF', brillo=.4, emision='#FFD58A', fuerza=.8),
 'M_BalizaRoja':    m('#FF3A22', brillo=.6, emision='#FF2410', fuerza=5.0),
})
# --- fase 4: la flota
MATERIALES.update({
 'M_BrisaMarfil':    m('#FBECCB', brillo=.68, emision='#4A3818', fuerza=.10),
 'M_BrisaTurquesa':  m('#12B4B4', brillo=.68, emision='#003A3C', fuerza=.15),
 'M_BrisaTecho':     m('#FFFAEC', brillo=.60, emision='#40382A', fuerza=.10),
 'M_Coral':          m('#F4573C', brillo=.55, emision='#4A0E04', fuerza=.12),
 'M_Espejo':         m('#B8CCE8', metal=.95, brillo=.95, emision='#24344E', fuerza=.4),
 'M_Paja':           m('#FFE9B4', brillo=.18, textura='Canasto_C.png', normal='Canasto_N.png', emision='#5A3E10', fuerza=.20),
 'M_Coco':           m('#7FA83A', brillo=.45, emision='#1E3006', fuerza=.15),
})
for _b in ('Brisa', 'Mirador', 'Lucero', 'Niebla', 'Orbita'):      # cada bus con sus sillas y cortinas
    MATERIALES[f'M_{_b}Interior'] = m('#FFFFFF', brillo=.90, textura=f'BusInterior{_b}_C.png', emision='#FFD9A0', fuerza=.85, texturaEmision=f'BusInterior{_b}_C.png')
    MATERIALES[f'M_{_b}Frente'] = m('#FFFFFF', brillo=.92, textura=f'BusFrente{_b}_C.png', emision='#FFD9A0', fuerza=.80, texturaEmision=f'BusFrente{_b}_C.png')
# --- temporadas 2, 3 y 4
for _n, _c in (('Coral', '#FF8A70'), ('Cielo', '#66CCE4'), ('Amarilla', '#FFD05A'), ('Menta', '#8CE4B4')): MATERIALES['M_Tabla' + _n] = m(_c, brillo=.24, textura='Tabla_C.png', normal='Tabla_N.png')
MATERIALES.update({
 'M_Paja':            m('#FFFFFF', brillo=.12, textura='Paja_C.png', normal='Paja_N.png', dosCaras=True),
 'M_HojaCoco':        m('#78B83A', brillo=.42, emision='#1E3A08', fuerza=.20, dosCaras=True),
 'M_Coco':            m('#7A5228', brillo=.30),
 'M_Caracol':         m('#FFD2BC', brillo=.55, emision='#5A3226', fuerza=.12, dosCaras=True),
 'M_EstrellaMar':     m('#FF7A3C', brillo=.25, emision='#5A1C04', fuerza=.18),
 'M_Frailejon':       m('#B4C898', brillo=.22, emision='#2E3C28', fuerza=.30, dosCaras=True),
 'M_FrailejonClaro':  m('#E8F0C4', brillo=.24, emision='#4A5434', fuerza=.30, dosCaras=True),
 'M_FrailejonSeco':   m('#94714A', brillo=.10, dosCaras=True),
 'M_Pino':            m('#2E7A58', brillo=.24, emision='#06241C', fuerza=.25, dosCaras=True),
 'M_PinoClaro':       m('#5CB078', brillo=.26, emision='#0E3420', fuerza=.25, dosCaras=True),
 'M_MuroPiedra':      m('#FFFFFF', brillo=.20, textura='MuroPiedra_C.png', normal='MuroPiedra_N.png'),
 'M_TejaParamo':      m('#FFFFFF', brillo=.36, textura='TejaParamo_C.png', normal='Teja_N.png'),
 'M_MusgoClaro':      m('#BFD27E', brillo=.10, textura='Hierba_C.png', normal='Hierba_N.png', emision='#1C2C08', fuerza=.15),
 'M_Cactus':          m('#4CA05E', brillo=.36, emision='#0A2E14', fuerza=.22),
 'M_CactusClaro':     m('#8ACB66', brillo=.36, emision='#1C3A0C', fuerza=.22),
 'M_Espina':          m('#FFF6D8', brillo=.30, emision='#6A5C3A', fuerza=.25, dosCaras=True),
 'M_Tuna':            m('#E8304E', brillo=.50, emision='#5A0412', fuerza=.30),
 'M_RocaRoja':        m('#FFFFFF', brillo=.14, textura='RocaRoja_C.png', normal='RocaRoja_N.png'),
 'M_ParedAdobe':      m('#E8A868', brillo=.10, textura='Revoque_C.png', normal='Revoque_N.png'),
 'M_ParedBlanca':     m('#FFF6E6', brillo=.14, textura='Revoque_C.png', normal='Revoque_N.png', emision='#3A3428', fuerza=.10),
 'M_VitralRojo':      m('#FF6A4A', brillo=.60, emision='#FF3A1E', fuerza=1.1),
 'M_VitralNaranja':   m('#FFA23C', brillo=.60, emision='#FF8A1E', fuerza=1.3),
 'M_VitralAmarillo':  m('#FFE070', brillo=.60, emision='#FFC83A', fuerza=1.5),
 'M_VitralRosa':      m('#FF8FB4', brillo=.60, emision='#FF5A8C', fuerza=1.1),
})
# --- segunda entrega: Carnaval y Espanto
for _b, _e in (('Carnaval', '#FFD9A0'), ('Espanto', '#8CFFC4')):
    MATERIALES[f'M_{_b}Interior'] = m('#FFFFFF', brillo=.90, textura=f'BusInterior{_b}_C.png', emision=_e, fuerza=.95, texturaEmision=f'BusInterior{_b}_C.png')
    MATERIALES[f'M_{_b}Frente'] = m('#FFFFFF', brillo=.92, textura=f'BusFrente{_b}_C.png', emision=_e, fuerza=.85, texturaEmision=f'BusFrente{_b}_C.png')
for _n in ('Interior', 'Frente'): MATERIALES['M_Espanto' + _n].update(emision='#FFFFFF', fuerza=1.15)
MATERIALES.update({
 'M_Carnaval':        m('#FFFFFF', brillo=.60, textura='Carnaval_C.png', emision='#FFFFFF', fuerza=.16, texturaEmision='Carnaval_C.png', dosCaras=True),
 'M_CarnavalPluma':   m('#FFFFFF', brillo=.40, textura='Carnaval_C.png', emision='#FFFFFF', fuerza=.50, texturaEmision='Carnaval_C.png', dosCaras=True),
 'M_CvRosa':          m('#F01E82', brillo=.66, emision='#6A0030', fuerza=.35, dosCaras=True),
 'M_CvNaranja':       m('#FF6A14', brillo=.62, emision='#6A1E00', fuerza=.30, dosCaras=True),
 'M_CvAmarillo':      m('#FFD01A', brillo=.62, emision='#A86A00', fuerza=.40, dosCaras=True),
 'M_CvVerde':         m('#3CC83C', brillo=.58, emision='#084A0A', fuerza=.30, dosCaras=True),
 'M_CvTurquesa':      m('#10BEBE', brillo=.66, emision='#004A50', fuerza=.35, dosCaras=True),
 'M_CvMorado':        m('#7A2ED8', brillo=.66, emision='#2A0866', fuerza=.40, dosCaras=True),
 'M_CvBlanco':        m('#FFFBF0', brillo=.60, emision='#B0A08A', fuerza=.34, dosCaras=True),
 'M_EspantoNegro':    m('#16223E', metal=.25, brillo=.86, emision='#0A1A34', fuerza=.45),
 'M_EspantoNoche':    m('#24365E', metal=.30, brillo=.84, emision='#0E2448', fuerza=.45),
 'M_EspantoPlata':    m('#A9C2CC', metal=.55, brillo=.82, emision='#2A5A58', fuerza=.45),
 'M_EspantoPanel':    m('#FFFFFF', metal=.10, brillo=.80, textura='Espanto_C.png', emision='#FFFFFF', fuerza=1.15, texturaEmision='Espanto_E.png'),
 'M_EspantoLuz':      m('#9CFFCB', brillo=.50, emision='#3CFF9C', fuerza=1.9),
 'M_FaroEspanto':     m('#E4FFF0', brillo=.60, emision='#8CFFC2', fuerza=2.4),
 'M_LetreroEspanto':  m('#8CFFD0', brillo=.30, textura='LetreroAlta_C.png', emision='#4CFFB0', fuerza=1.5, texturaEmision='LetreroAlta_C.png'),
 'M_Bruma':           m('#C4F5DC', brillo=.10, emision='#2FC08A', fuerza=.55),
 'M_FlorLuna':        m('#F2FFF4', brillo=.40, emision='#7CE8B4', fuerza=.55, dosCaras=True),
 'M_HojaLuna':        m('#3F7A6C', brillo=.40, emision='#0E3A34', fuerza=.40, dosCaras=True),
 'M_EspantoBaul':     m('#5A4468', brillo=.40, textura='Cuero_C.png', emision='#1C1030', fuerza=.30),
})
# --- segunda entrega: suelos de los paisajes nuevos
MATERIALES.update({
 'M_HierbaSeca':    m('#FFFFFF', brillo=.10, textura='HierbaSeca_C.png', normal='HierbaSeca_N.png', relieve=.8),
 'M_Arena':         m('#FFFFFF', brillo=.16, textura='Arena_C.png', normal='Arena_N.png', relieve=.8),
 'M_Paramo':        m('#FFFFFF', brillo=.10, textura='Paramo_C.png', normal='Paramo_N.png', relieve=.8),
 'M_TierraRoja':    m('#FFFFFF', brillo=.12, textura='TierraRoja_C.png', normal='TierraRoja_N.png', relieve=.9),
})
# --- terror: La curva 32
MATERIALES.update({
 'M_MaderaSeca': m('#FFFFFF', brillo=.14, textura='MaderaSeca_C.png', normal='Madera_N.png', emision='#1C2430', fuerza=.20),
 'M_TroncoSeco':    m('#FFFFFF', brillo=.12, textura='TroncoSeco_C.png', normal='TroncoSeco_N.png'),
 'M_BarbaViejo':    m('#9DB891', brillo=.10, emision='#3C6A50', fuerza=.22, dosCaras=True),
 'M_PajaSeca':      m('#A59C6A', brillo=.12, emision='#2E3420', fuerza=.15, dosCaras=True),
 'M_Musgo': m('#5B6B4C', brillo=.10, textura='Follaje_C.png', normal='Follaje_N.png'),
 'M_PiedraMusgo': m('#DCE6DE', brillo=.22, textura='LosaPiedra_C.png', normal='LosaPiedra_N.png'),
 'M_ParedVieja':    m('#FFFFFF', brillo=.10, textura='ParedVieja_C.png', normal='ParedVieja_N.png'),
 'M_TejaVieja': m('#FFFFFF', brillo=.22, textura='TejaVieja_C.png', normal='Teja_N.png'),
 'M_PintaVieja': m('#7FB4AC', brillo=.16, textura='MaderaSeca_C.png', normal='Madera_N.png'),
 'M_VentanaMuerta': m('#0F1C22', brillo=.80, emision='#123A36', fuerza=.35),
 'M_VentanaSola':   m('#FFFFFF', brillo=.50, textura='VentanaLuz_C.png', emision='#FFA43C', fuerza=2.4, texturaEmision='VentanaLuz_C.png'),
 'M_FarolRojo': m('#FF5226', brillo=.50, emision='#FF2408', fuerza=2.6),
 'M_Oxido':         m('#FFFFFF', metal=.10, brillo=.18, textura='Oxido_C.png', normal='Oxido_N.png'),
 'M_BusViejo':      m('#FFFFFF', brillo=.22, textura='BusViejo_C.png', normal='Oxido_N.png'),
 'M_BusViejoFranja':m('#7FB0A8', brillo=.22, textura='BusViejo_C.png', normal='Oxido_N.png'),
 'M_VidrioSucio':   m('#FFFFFF', brillo=.62, textura='VidrioSucio_C.png', emision='#2A5A50', fuerza=.22),
 'M_LetreroViejo':  m('#8C9488', brillo=.3, textura='Letrero13_C.png', emision='#FFFFFF', fuerza=.12, texturaEmision='Letrero13_C.png'),
 'M_AguaNegra': m('#46644E', brillo=.92, textura='Agua_C.png', normal='Agua_N.png', emision='#06201C', fuerza=.30, uvCorre=[.05, 0]),
})
MATERIALES.update({
 'M_Chiva':          m('#FFFFFF', brillo=.58, textura='Chiva_C.png', emision='#FFFFFF', fuerza=.10, texturaEmision='Chiva_C.png'),
 'M_ChivaRojo':      m('#C81E1E', brillo=.72, emision='#3A0404', fuerza=.15),
 'M_ChivaAmarillo':  m('#FFBC1E', brillo=.62, emision='#4A2C00', fuerza=.15),
 'M_ChivaAzul':      m('#1E56B8', brillo=.62, emision='#04143A', fuerza=.15),
 'M_ChivaTecho':     m('#FFE2A8', brillo=.20, emision='#FFC466', fuerza=1.5),
 'M_ChivaBanco':     m('#E79A52', brillo=.40, textura='Madera_C.png', normal='Madera_N.png', emision='#A04A14', fuerza=.80),
 'M_Bombillo':       m('#FFF0C8', brillo=.60, emision='#FFD27A', fuerza=1.6),
})
MATERIALES.update({
 'M_Orbita':         m('#FFFFFF', metal=.15, brillo=.82, textura='Orbita_C.png', emision='#FFFFFF', fuerza=.45, texturaEmision='Orbita_C.png'),
 'M_OrbitaCabina':   m('#FFFFFF', brillo=.95, textura='OrbitaCabina_C.png', emision='#FFFFFF', fuerza=.60, texturaEmision='OrbitaCabina_C.png'),
 'M_OrbitaPerla':    m('#EFEBFA', metal=.05, brillo=.82, emision='#4A4478', fuerza=.18),
 'M_OrbitaOscuro':   m('#2A2E54', metal=.80, brillo=.76, emision='#0C0E28', fuerza=.30),
 'M_OrbitaVioleta':  m('#7C38EA', metal=.45, brillo=.80, emision='#4410B4', fuerza=.55),
 'M_LuzCian':        m('#C8FCFF', brillo=.70, emision='#22E2FF', fuerza=2.2),
 'M_LuzVioleta':     m('#F2DCFF', brillo=.70, emision='#A646FF', fuerza=2.2),
 'M_FaroOrbita':     m('#FFF3D0', brillo=.85, emision='#FFDC8C', fuerza=3.2),
 'M_FaroAmbar':      m('#FFC04A', brillo=.85, emision='#FF9A1E', fuerza=1.25),
 'M_Chorro':         m('#FFFFFF', brillo=.10, textura='Chorro_C.png', transparente=True, alfa=.9, dosCaras=True, emision='#36DEFF', fuerza=1.2, texturaEmision='Chorro_C.png'),
})
MATERIALES.pop('M_OrbitaFrente', None)                      # su cabina va pintada aparte
MATERIALES.update({
 'M_Cobre':          m('#E08A4E', metal=.80, brillo=.78, emision='#6A2A0A', fuerza=.35),
 'M_CobreClaro':     m('#F6A468', metal=.35, brillo=.70, emision='#8A3C10', fuerza=.40),
 'M_MiradorTeja':    m('#BE4527', brillo=.70, emision='#3A0C04', fuerza=.18),
 'M_MiradorCristal': m('#FFFFFF', brillo=.94, textura='Mirador_C.png', emision='#FFFFFF', fuerza=.50, texturaEmision='Mirador_C.png'),
})
MATERIALES.update({
 'M_LuceroNoche':    m('#1B2C7E', metal=.10, brillo=.86, emision='#0A1450', fuerza=.35),
 'M_LuceroCielo':    m('#3D6BE0', metal=.10, brillo=.82, emision='#10287A', fuerza=.35),
 'M_LuceroOro':      m('#FFD27A', metal=.35, brillo=.80, emision='#A8680F', fuerza=.50),
 'M_LuceroEstrella': m('#FFF2C0', brillo=.60, emision='#FFD566', fuerza=1.15),
 'M_Guitarra':       m('#F0983E', brillo=.75, textura='Madera_C.png', normal='Madera_N.png', emision='#4A1E04', fuerza=.30),
})
MATERIALES.update({
 'M_NieblaVerde':    m('#0F5A41', metal=.05, brillo=.78, emision='#04291E', fuerza=.30),
 'M_NieblaPlata':    m('#DCE6EE', metal=.45, brillo=.82, emision='#4A5A6C', fuerza=.40),
 'M_NieblaPinos':    m('#FFFFFF', brillo=.78, textura='Niebla_C.png', emision='#FFFFFF', fuerza=.22, texturaEmision='Niebla_C.png'),
 'M_Canoa':          m('#D8502E', brillo=.80, emision='#4A1004', fuerza=.22),
})
# --- segunda entrega: piezas del tablero, gente y mapa
MATERIALES.update({
 'M_Gente':          m('#FFFFFF', brillo=.30, textura='Gente_C.png', emision='#FFFFFF', fuerza=.16, texturaEmision='Gente_C.png'),
 'M_Engrane':        m('#FFC24A', metal=.55, brillo=.72, emision='#9A5A08', fuerza=.45),
 'M_EngraneOscuro':  m('#8A5A1E', metal=.60, brillo=.55, emision='#2E1A04', fuerza=.30),
 'M_Cadena':         m('#B4BECC', metal=.60, brillo=.75, emision='#3C4A60', fuerza=.45),
 'M_LosaPiedra':     m('#FFFFFF', brillo=.30, textura='LosaPiedra_C.png', normal='LosaPiedra_N.png', relieve=.9),
 'M_LosaCanto':      m('#7C8488', brillo=.22, textura='Piedra_C.png', normal='Piedra_N.png'),
 'M_MarcoDoradoHierro': m('#7C8A90', metal=.65, brillo=.58, emision='#24302E', fuerza=.35),
 'M_Grietas':        m('#FFFFFF', brillo=.05, textura='Grietas_C.png', transparente=True, alfa=1),
 'M_RielFlecha':     m('#9CE8C4', metal=.10, brillo=.50, emision='#3FCF96', fuerza=.50),
 'M_RielPlaca':      m('#39444A', metal=.55, brillo=.45, emision='#0E1616', fuerza=.25),
 'M_Lodo':           m('#8E7C6E', brillo=.55, textura='Tierra_C.png', normal='Tierra_N.png'),
 'M_Charco':         m('#24343C', metal=.05, brillo=.95, emision='#1C3A48', fuerza=.45),
 'M_HojaCuaderno':   m('#FFFFFF', brillo=.10, textura='HojaCuaderno_C.png', emision='#FFE9B0', fuerza=.42, texturaEmision='HojaCuaderno_C.png', dosCaras=True),
 'M_ParedAmarilla':  m('#FFC857', brillo=.14, textura='Revoque_C.png', normal='Revoque_N.png'),
 'M_ParedCoral':     m('#F58A6A', brillo=.14, textura='Revoque_C.png', normal='Revoque_N.png'),
 'M_ParedCielo':     m('#7CC6DC', brillo=.14, textura='Revoque_C.png', normal='Revoque_N.png'),
 'M_PintaBlanca':    m('#FFF6E4', brillo=.35, emision='#4A4030', fuerza=.10),
 'M_PintaVerde':     m('#1E8A5A', brillo=.42, emision='#04281A', fuerza=.18),
 'M_PintaAzul':      m('#2468C8', brillo=.42, emision='#061C44', fuerza=.18),
 'M_PintaRoja':      m('#D23A2A', brillo=.45, emision='#3A0804', fuerza=.18),
 'M_LetreroPeaje':   m('#FFFFFF', brillo=.40, textura='LetreroPeaje_C.png', emision='#FFFFFF', fuerza=.85, texturaEmision='LetreroPeaje_C.png'),
})
# --- tercera entrega: Ruta 3013 (Arte Futuro). uv_mundo = 1: la textura se pega al mundo (xz) y no a la pieza
MATERIALES.update({
 'M_SueloFuturo':   m('#FFFFFF', brillo=.12, textura='SueloFuturo_C.png', normal='SueloFuturo_N.png', relieve=.7, mosaico=(1 / 3, 1 / 3), emision='#FFFFFF', fuerza=.55, texturaEmision='SueloFuturo_E.png', uv_mundo=1),
 'M_SurcoFuturo':   m('#FFFFFF', brillo=.36, textura='FollajeFuturo_C.png', normal='Follaje_N.png', emision='#1E4A78', fuerza=.22),
 'M_LosaFuturo':    m('#FFFFFF', brillo=.50, textura='BaldosaFuturo_C.png', normal='BaldosaFuturo_N.png', relieve=.6),
 'M_LosaFuturoBase': m('#2B2760', metal=.35, brillo=.60, emision='#120E3A', fuerza=.30),
 'M_LosaFuturoLuz': m('#9BEFF2', brillo=.50, emision='#2FC9DA', fuerza=.85),
 'M_ViaFuturo':     m('#FFFFFF', brillo=.60, textura='ViaFuturo_C.png', normal='ViaFuturo_N.png', relieve=.35, brilloEnAlfa=True),
 'M_PerlaFuturo':   m('#E6E4FB', metal=.05, brillo=.62, emision='#3C3870', fuerza=.16),
 'M_LuzVia':        m('#D2FBFF', brillo=.45, emision='#3FE0EA', fuerza=.42),
 'M_LineaFuturo':   m('#FFC9F2', brillo=.30, emision='#E86AD8', fuerza=.32),
 'M_Vacio':         m('#FFFFFF', brillo=.40, textura='Vacio_C.png', emision='#FFFFFF', fuerza=.95, texturaEmision='Vacio_C.png', uvCorre=[-.05, 0]),
 'M_Estrellas':     m('#FFFFFF', brillo=.10, textura='Estrellas_C.png', transparente=True, alfa=.95, emision='#FFFFFF', fuerza=.80, texturaEmision='Estrellas_C.png', uvCorre=[-.16, 0]),
 'M_RocaFuturo':    m('#A79DE6', brillo=.30, textura='Piedra_C.png', normal='Piedra_N.png', emision='#160E3C', fuerza=.25),
 'M_CristalTurquesa': m('#7FE9EC', metal=.05, brillo=.85, emision='#128CA4', fuerza=.34),
 'M_CristalMagenta': m('#F39BE6', metal=.05, brillo=.85, emision='#9A2690', fuerza=.34),
 'M_LuzPuente':     m('#3F92C4', brillo=.75, emision='#1A6FA6', fuerza=.42),
 'M_LuzOrilla':     m('#B77BEA', brillo=.50, emision='#8A3FD6', fuerza=.45),
 'M_AroAgujero':    m('#FFFFFF', brillo=.40, emision='#FFFFFF', fuerza=.55),
 'M_Remolino':      m('#FFFFFF', brillo=.15, textura='Remolino_C.png', transparente=True, emision='#FFFFFF', fuerza=.55, texturaEmision='Remolino_C.png'),
 'M_NegroHoyo':     m('#020108', brillo=.0),
 'M_HojaFuturo':    m('#86C6E4', brillo=.50, textura='HojaFuturo_C.png', normal='Hoja_N.png', dosCaras=True, emision='#173A66', fuerza=.30),
 'M_HojaFuturoClara': m('#FFFFFF', brillo=.50, textura='HojaFuturo_C.png', normal='Hoja_N.png', dosCaras=True, emision='#2A5C88', fuerza=.30),
 'M_FlorFuturo':    m('#FF8FE0', brillo=.30, emision='#D23CB4', fuerza=.45, dosCaras=True),
 'M_CerezaLuz':     m('#FF5A8C', brillo=.70, emision='#E01E5A', fuerza=.60),
 'M_VidrioFuturo':  m('#BFE9F6', brillo=.95, transparente=True, alfa=.12, emision='#3E8FB4', fuerza=.18),
 'M_AmbarFuturo':   m('#FFD48A', brillo=.60, emision='#FF9E2E', fuerza=1.15),
 'M_TejaFuturo':    m('#FFFFFF', brillo=.55, textura='TejaFuturo_C.png', normal='Teja_N.png'),
 'M_ParedFuturo':   m('#EDE3FA', brillo=.16, textura='Revoque_C.png', normal='Revoque_N.png', emision='#4A3A78', fuerza=.14),
 'M_ZocaloFuturo':  m('#B8357E', brillo=.30, textura='Revoque_C.png', normal='Revoque_N.png', emision='#5A0E38', fuerza=.20),
 'M_PintaTurquesa': m('#25BDB8', brillo=.42, emision='#0B5A60', fuerza=.25),
 'M_PintaMagenta':  m('#E75AA6', brillo=.42, emision='#6A1648', fuerza=.25),
 'M_PintaSol':      m('#FFC24A', brillo=.40, emision='#7A4606', fuerza=.25),
 'M_PalmaLuz':      m('#48D2C6', brillo=.45, dosCaras=True, emision='#0E7C8C', fuerza=.34),
 'M_TroncoLuz':     m('#CFC8FA', brillo=.30, textura='Palma_C.png', normal='Palma_N.png', emision='#3A2F86', fuerza=.35),
 'M_CascadaFuturo': m('#A9EEFF', brillo=.60, textura='Cascada_C.png', mosaico=(2.2, .8), emision='#2A8CC8', fuerza=.55, texturaEmision='Cascada_C.png', uvCorre=[0, -.45]),
 'M_Holograma':     m('#8FF6F2', brillo=.10, transparente=True, alfa=.42, emision='#38D6DC', fuerza=.75, dosCaras=True),
 'M_HazFuturo':     m('#8FF6F2', brillo=.10, transparente=True, alfa=.22, alfaVertice=True, emision='#38C8DC', fuerza=.60, dosCaras=True),
 'M_LetreroHolo':   m('#FFFFFF', brillo=.10, textura='LetreroHolo_C.png', transparente=True, emision='#FFFFFF', fuerza=.95, texturaEmision='LetreroHolo_C.png', dosCaras=True),
 'M_MapaHolo':      m('#FFFFFF', brillo=.10, textura='MapaHolo_C.png', transparente=True, emision='#FFFFFF', fuerza=.80, texturaEmision='MapaHolo_C.png', dosCaras=True),
 'M_RuanaF':        m('#FFFFFF', brillo=.10, textura='Ruana_C.png', dosCaras=True, emision='#FFFFFF', fuerza=.45, texturaEmision='Ruana_C.png'),
 'M_HojaCafeFuturo': m('#FFFFFF', brillo=.58, textura='HojaCafeFuturo_C.png', normal='HojaCafe_N.png', dosCaras=True, emision='#14406A', fuerza=.25),
 'M_DomoFuturo':    m('#5AD0C8', metal=.10, brillo=.85, emision='#148A90', fuerza=.45),
})
# --- tercera entrega de la flota (Arte Buses): Manigua, Trasnocho, Greca, Rugido, Batiscafo, Paletero y Tuerca
import r13_mat_flota3; r13_mat_flota3.suma(MATERIALES, m)
# --- los Elementos (1.1.0): Candela, Aguacero y Centella
import r13_mat_flota4; r13_mat_flota4.suma(MATERIALES, m)
import r13_mat_vida4; r13_mat_vida4.suma(MATERIALES, m)
