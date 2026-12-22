# -*- coding: utf-8 -*-
"""Materiales del mundo mas colorido (1.1.0): arboles en flor, heliconias, cayenas y florecitas.
tonoA y tonoB: dos tintes que la superficie mezcla despacio por el mundo, para que ni el pasto ni las hojas sean de un solo verde."""
def suma(MATERIALES, m):
    H = lambda c, e, f=.22, b=.28, **k: m(c, brillo=b, emision=e, fuerza=f, dosCaras=True, **k)
    MATERIALES.update({
        'M_HojaGuayacan': H('#FFAA00', '#A85A00', .30), 'M_HojaGuayacanClara': H('#FFE036', '#C08A00', .34),
        'M_HojaOcobo': H('#E8479E', '#8A0C50', .28), 'M_HojaOcoboClara': H('#FFA0D4', '#B0407A', .30),
        'M_HojaGualanday': H('#8E3FE0', '#3E0CA0', .32), 'M_HojaGualandayClara': H('#CB8CFF', '#6A2CC8', .32),
        'M_HojaAlmendro': H('#D8481C', '#6A1000', .26, .40), 'M_HojaAlmendroClara': H('#FF9A2E', '#8A3600', .28, .40), 'M_HojaTrupillo': H('#6FA83A', '#203E04', .18), 'M_HojaTrupilloClara': H('#A8CC4A', '#3E5406', .20),
        'M_HojaPlatano': H('#3FA845', '#0C3A10', .20, .46), 'M_HojaPlatanoClara': H('#7FD44A', '#1E4A0A', .20, .46), 'M_HojaAgave': H('#5CC0A4', '#0C3C34', .24, .40), 'M_HojaAgaveClara': H('#A6E6C4', '#1E5444', .22, .40),
        'M_PetaloBlanco': H('#FFFDF4', '#9A9480', .34), 'M_PetaloAmarillo': H('#FFD21E', '#B07400', .36), 'M_PetaloNaranja': H('#FF7A1C', '#9A2E00', .34), 'M_PetaloRojo': H('#FF2E2A', '#8A0008', .32), 'M_PetaloRosa': H('#FF5CB4', '#A01060', .32), 'M_PetaloLila': H('#A97AFF', '#4A20C0', .34), 'M_PetaloAzul': H('#4C86FF', '#1030B0', .36),
        'M_HongoLuz': m('#3FA89C', brillo=.40, emision='#1C9C94', fuerza=.62), 'M_HongoPie': m('#A8C8C0', brillo=.20, emision='#1C5A54', fuerza=.4), 'M_PetaloLuz': m('#6FD4E6', brillo=.4, emision='#1890B8', fuerza=.65, dosCaras=True), 'M_PetaloNeon': m('#FF8AE4', brillo=.4, emision='#E0209A', fuerza=.9, dosCaras=True),
    })
    T = lambda n, a, b, **k: MATERIALES[n].update(tonoA=a, tonoB=b, **k)
    T('M_Hierba', '#C4F0B4', '#FFF6A8'); T('M_HierbaClara', '#D2F4BE', '#FFF4AE')
    MATERIALES['M_Hierba']['color'] = '#E4EAC8'
    for n in ('M_Hoja', 'M_HojaClara', 'M_HojaCafe', 'M_Brizna'): T(n, '#B8F0C0', '#FFF08C', tonoEscala=2.4)
    for n in ('M_Follaje', 'M_FollajeClaro'): T(n, '#B4F0C8', '#FFEE90', tonoEscala=2.4)
    for n in ('M_HojaPalma', 'M_HojaCoco'): T(n, '#B4F4B8', '#FFF6A0', tonoEscala=2.4)
    T('M_Paramo', '#A6E09A', '#F2EFA6'); MATERIALES['M_Paramo']['color'] = '#DCF6C4'; T('M_Arena', '#FFF8E4', '#FFDDA6'); T('M_TierraRoja', '#DDF2DC', '#FFDCBC')
    for n in ('M_Frailejon', 'M_FrailejonClaro'): T(n, '#C8F0D0', '#FFF4B0', tonoEscala=2.4)
    for n in ('M_Pino', 'M_PinoClaro'): T(n, '#A8F0E0', '#E4F8A0', tonoEscala=2.4)
    for n in ('M_Cactus', 'M_CactusClaro'): T(n, '#B0F4D8', '#F0F8A0', tonoEscala=2.4)
