# -*- coding: utf-8 -*-
"""Materiales de los tres Elementos, 1.1.0 (lo llama r13_materiales.py al final)."""
def suma(MATERIALES, m):
    MATERIALES.update({
     # Candela
     'M_Candela':        m('#FFFFFF', brillo=.66, textura='Candela_C.png', emision='#FFFFFF', fuerza=.26, texturaEmision='Candela_C.png'),
     'M_CaLuz':          m('#FFFFFF', brillo=.70, textura='Candela_C.png', emision='#FFF0D0', fuerza=1.05, texturaEmision='Candela_C.png'),
     'M_CaBrasa':        m('#FFFFFF', brillo=.40, textura='CandelaBrasa_C.png', emision='#FFD8B0', fuerza=.85, texturaEmision='CandelaBrasa_C.png'),
     'M_CaLlama':        m('#FFFFFF', brillo=.40, textura='CandelaLlama_C.png', emision='#FFE0B0', fuerza=1.05, texturaEmision='CandelaLlama_C.png', uvCorre=[-.55, 0]),
     'M_CaCobre':        m('#F08A4A', metal=.50, brillo=.86, emision='#9A3408', fuerza=.40),
     'M_CaCarbon':       m('#33191C', metal=.10, brillo=.62, emision='#1C0608', fuerza=.25),
     'M_CaOro':          m('#FFC23A', metal=.30, brillo=.80, emision='#A85A00', fuerza=.42),
     # Aguacero
     'M_Aguacero':       m('#FFFFFF', brillo=.84, textura='Aguacero_C.png', emision='#FFFFFF', fuerza=.20, texturaEmision='Aguacero_C.png'),
     'M_AgLuz':          m('#FFFFFF', brillo=.94, textura='Aguacero_C.png', emision='#F0FFFF', fuerza=.66, texturaEmision='Aguacero_C.png'),
     'M_AgOla':          m('#FFFFFF', brillo=.90, textura='AguaceroOla_C.png', emision='#D8F8FF', fuerza=.42, texturaEmision='AguaceroOla_C.png', uvCorre=[-.32, 0]),
     'M_AgEspuma':       m('#F4FEFF', brillo=.55, emision='#7ACDE8', fuerza=.34),
     'M_AgPerla':        m('#D6F4F2', metal=.18, brillo=.88, emision='#3E98AC', fuerza=.30),
     'M_AgMar':          m('#0C52A6', brillo=.80, emision='#04224E', fuerza=.30),
     'M_AgCoral':        m('#FF6A5E', brillo=.66, emision='#7A1410', fuerza=.30),
     'M_AgVidrio':       m('#BFF2FF', brillo=.96, transparente=True, alfa=.13, emision='#5AC8EA', fuerza=.16),
     # Centella
     'M_Centella':       m('#FFFFFF', metal=.12, brillo=.80, textura='Centella_C.png', emision='#FFFFFF', fuerza=.24, texturaEmision='Centella_C.png'),
     'M_CeLuz':          m('#FFFFFF', brillo=.90, textura='Centella_C.png', emision='#F0F4FF', fuerza=.85, texturaEmision='Centella_C.png'),
     'M_CeRayo':         m('#FFFFFF', brillo=.60, textura='CentellaRayo_C.png', emision='#FFF4C0', fuerza=1.10, texturaEmision='CentellaRayo_C.png', uvCorre=[-1.1, 0]),
     'M_CeNoche':        m('#3040B4', metal=.30, brillo=.86, emision='#141E6A', fuerza=.42),
     'M_CeAcero':        m('#AEBEEC', metal=.50, brillo=.88, emision='#3E4C8A', fuerza=.30),
     'M_CeCobre':        m('#F0905A', metal=.50, brillo=.88, emision='#8A3A10', fuerza=.36),
     'M_CeVioleta':      m('#7C56E6', brillo=.80, emision='#2C1280', fuerza=.40),
     'M_CeEsfera':       m('#D8F8FF', brillo=.96, emision='#6AE8FF', fuerza=1.55),
     'M_FaroCentella':   m('#E8FBFF', brillo=.95, emision='#9AF0FF', fuerza=2.2),
    })
