"""MBAO - STRUCTURE TERRASSE (C-016) : continuité de la structure pour la cuisine fermée + la toilette (reprise de l'édicule).

python3 -I projet/esquisse/pdf_structure_terrasse.py
  -> projet/livrables/MBAO_Terrasse_structure_indiceA.pdf (p.1 plan de coffrage, p.2 métré béton + hypothèses)
  -> projet/metre/terrasse_structure_beton.json

Fond de la page 1 = page « COFFRAGE EDICULE » du coffrage D&F (cadre, cartouche, axes, édicule réalisé), échelle relevée 52.35 pt/m
(axes 1 -> 3 = 284.3 pt = 5.43 m) ; le neuf est dessiné par-dessus avec les mêmes axes (relevés sur le vectoriel : voir AX / AY).
Hypothèses (à viser par l'ingénieur) : section 15/15 des poteaux (comme K0 de l'édicule), poutres 15x40 / 15x30 (types de l'édicule), dalle 20+4
(cuisine, comme N5) et 12+4 (toilette, comme N4/N6), dalle haute au niveau de l'édicule +14.05.
"""
import json, os, sys
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
SRC = os.path.join(PROJ, 'source', 'PROJET_MBAO_Structure_Plan_Coffrage.pdf')
OUT = os.path.join(PROJ, 'livrables', 'MBAO_Terrasse_structure_indiceA.pdf')
OUTJ = os.path.join(PROJ, 'metre', 'terrasse_structure_beton.json')
PG_EDI = 5
K = 52.35                                                   # pt par m (relevé)
X0, Y0 = 202.5, 159.6                                       # axe 1 / axe G (pt)
AX = {1: 0.0, 3: 5.43, 4: 8.425}                            # m depuis l'axe 1
AY = {'G': 0.0, 'F': 3.57, 'E': 4.98}                      # m depuis l'axe G
MAG, ROU, JAU, NOI, BLE, GRI = (1, 0, 1), (1, 0, 0), (1, 0.75, 0), (0, 0, 0), (0, 0, 1), (0.45, 0.45, 0.45)
def X(m): return X0 + K * m
def Y(m): return Y0 + K * m

# ----------------------------------------------------------------------------- données de structure
C = 0.15                                                    # côté des poteaux K0 15/15
H_POT = 3.00                                                # hauteur de béton d'un poteau (terrasse 10.65 -> dessous de poutre 13.65)
POTEAUX = [  # nom, axe x, axe y, état
    ('G1', 'x1', 'G', 'réalisé'), ('G3', 'x3', 'G', 'réalisé'),
    ('E1', 'x1', 'E', 'édicule'), ('E3', 'x3', 'E', 'édicule'),
    ('F3', 'x3', 'F', 'neuf'), ('F4', 'x4', 'F', 'neuf'), ('E4', 'x4', 'E', 'neuf')]
# poutres neuves : nom, (x1,y1)->(x2,y2) en axes, section b/h, longueur LIBRE (entre nus des poteaux) calculée plus bas
POUTRES = [
    ('T1', ('x1', 'G'), ('x3', 'G'), 0.15, 0.60, 'poutre nord (mitoyen), 15x60 (client 04/12)'),
    ('T2', ('x1', 'G'), ('x1', 'E'), 0.15, 0.40, 'poutre ouest de la cuisine, section de B11'),
    ('T3', ('x3', 'G'), ('x3', 'E'), 0.15, 0.40, 'poutre est de la cuisine (appui intermédiaire F3)'),
    ('T4', ('x3', 'F'), ('x4', 'F'), 0.15, 0.30, 'poutre nord de la toilette (même section que B8)'),
    ('T5', ('x3', 'E'), ('x4', 'E'), 0.15, 0.40, 'poutre sud de la toilette = prolongement de X1'),
    ('T6', ('x4', 'F'), ('x4', 'E'), 0.15, 0.50, 'poutre est de la toilette, 15x50 (continuité future)')]
DALLES = [  # nom, nus intérieurs: largeur x (m) , portée y (m), épaisseur, hourdis h
    ('N7 cuisine', 5.28, 4.83, '20+4', 0.20), ('N8 toilette', 2.85, 1.26, '12+4', 0.12)]
NERV_B, ENTRAXE, COMPR = 0.10, 0.50, 0.04                   # nervure 10 cm, entraxe 50 cm, table de compression 4 cm
HOURDIS_M2 = 10                                             # hourdis 0.20 x 0.40 : 10 / m2 (entraxe 0.50)
DOS = {'ciment_t': 0.35, 'sable_m3': 0.40, 'gravier_m3': 0.80}   # par m3 de béton : base de prix de l'atelier (BA_POT, BA_POU...)
PERTE = 1.10                                                # +10 % (demande client 04/12)
SAC = 0.05


def pt(nx, ny): return AX[int(nx[1:])], AY[ny]


def longueur_libre(a, b):
    (xa, ya), (xb, yb) = pt(*a), pt(*b)
    L = abs(xb - xa) + abs(yb - ya)                            # poutres horizontales ou verticales
    # moins un demi-poteau à chaque extrémité (poteau présent aux deux bouts)
    return L - C


def metre():
    out = {'poteaux': [], 'poutres': [], 'dalles': []}
    vp = 0
    for nom, nx, ny, etat in POTEAUX:
        if etat == 'neuf':
            v = C * C * H_POT; vp += v
            out['poteaux'].append({'nom': nom, 'b': C, 'h': C, 'H': H_POT, 'm3': round(v, 4)})
    vb = 0
    for nom, a, b, bb, hh, note in POUTRES:
        L = longueur_libre(a, b)
        # T3 : poteau intermédiaire F3 -> un demi-poteau en moins de chaque côté
        if nom == 'T3': L -= C
        if nom == 'T6': L = 1.26                                   # entre nus : toilette 1.26 (plan terrasse indice C)
        v = bb * hh * L; vb += v
        out['poutres'].append({'nom': nom, 'b': bb, 'h': hh, 'L': round(L, 3), 'm3': round(v, 4), 'note': note})
    vd = 0; hourdis = 0
    for nom, lx, ly, ep, hh in DALLES:
        s = lx * ly
        e = COMPR + NERV_B * hh / ENTRAXE
        v = s * e; vd += v; hourdis += s * HOURDIS_M2
        out['dalles'].append({'nom': nom, 'epaisseur': ep, 'S': round(s, 2), 'm3_par_m2': round(e, 4), 'm3': round(v, 3)})
    net = vp + vb + vd; cmd = net * PERTE
    out.update({'poteaux_m3': round(vp, 3), 'poutres_m3': round(vb, 3), 'dalles_m3': round(vd, 3), 'beton_net_m3': round(net, 2),
                'beton_commande_m3': round(cmd, 2), 'perte': '+10 %', 'hourdis': int(round(hourdis * PERTE)),
                'ciment_t': round(cmd * DOS['ciment_t'], 2), 'ciment_sacs_50kg': int(-(-cmd * DOS['ciment_t'] / SAC // 1)),
                'sable_m3': round(cmd * DOS['sable_m3'], 2), 'gravier_m3': round(cmd * DOS['gravier_m3'], 2),
                'dosage': 'béton dosé à 350 kg/m3 : 0,35 t ciment + 0,40 m3 sable + 0,80 m3 gravier par m3 (base de prix de l\'atelier)'})
    return out



# ----------------------------------------------------------------------------- maçonnerie (agglos creux de 15, base de prix de l'atelier : AGC)
H_ETAGE = 3.40                                              # terrasse +10.65 -> dalle haute +14.05 ; hauteur de mur = 3.40 - hauteur de la poutre qui le couvre
MURS = [  # nom, longueur libre (m), poutre au-dessus (m), ouvertures (nom, l, h)
    ('Cuisine - mur nord (mitoyen)', 5.28, 0.60, []),
    ('Cuisine - mur ouest', 4.83, 0.40, []),
    ('Cuisine - mur est (dont mur ouest de la toilette)', 4.68, 0.40, [('fenêtre cuisine', 2.00, 1.25)]),
    ('Cuisine - mur sud (côté escalier)', 5.28, 0.40, [('porte cuisine', 0.95, 2.20)]),
    ('Toilette - mur nord', 2.85, 0.30, [('fenêtre toilette', 1.00, 0.60)]),
    ('Toilette - mur est', 1.26, 0.50, []),
    ('Toilette - mur sud', 2.85, 0.40, [('porte toilette', 0.95, 2.20)])]
AGC_M2, CIM_M2, SAB_M2 = 13.1, 0.006, 0.022                 # par m2 de mur : agglos, ciment (t), sable (m3) - base AGC (mortier dosé à 300, joints et casse compris)
LINTEAU = 0.15 * 0.20                                       # linteaux béton 15x20, appui 0.20 de chaque côté


def maconnerie():
    out = {'murs': [], 'S_brute': 0, 'S_ouvertures': 0}
    ling = 0.0
    for nom, L, hp, ouv in MURS:
        h = round(H_ETAGE - hp, 2); brute = L * h; o = sum(l * hh for _, l, hh in ouv)
        out['murs'].append({'nom': nom, 'L': L, 'h': h, 'S_brute': round(brute, 2), 'ouvertures': round(o, 2), 'S_nette': round(brute - o, 2)})
        out['S_brute'] += brute; out['S_ouvertures'] += o
        ling += sum(l + 0.40 for _, l, hh in ouv)
    net = out['S_brute'] - out['S_ouvertures']
    # ouvrages intérieurs (C-017) : contour du bac (2 rangs = 0.40, 15 cm, côtés sud 1.87 et ouest 0.95) et pieds du plan de travail (6 x 0.60 x 0.80)
    s_bac, s_pieds, v_pdt = (1.87 + 0.95) * 0.40, 6 * 0.60 * 0.80, 5.286 * 0.08
    extra = s_bac + s_pieds
    out.update({'S_bac': round(s_bac, 3), 'S_pieds': round(s_pieds, 2), 'plateau_m3_net': round(v_pdt, 3), 'plateau_m3_commande': round(v_pdt * PERTE, 3)})
    net_tot = net + extra
    cmd = net_tot * PERTE
    vl = ling * LINTEAU * PERTE
    out.update({'S_brute': round(out['S_brute'], 2), 'S_ouvertures': round(out['S_ouvertures'], 2), 'S_nette': round(net, 2),
                'agglos_nets': int(round(net_tot * AGC_M2)), 'agglos_commande': int(-(-net_tot * AGC_M2 * PERTE // 1)),
                'mortier_ciment_t': round(cmd * CIM_M2, 3), 'mortier_sable_m3': round(cmd * SAB_M2, 2),
                'linteaux_ml': round(ling, 2), 'linteaux_m3_commande': round(vl, 3),
                'linteaux_ciment_t': round(vl * DOS['ciment_t'], 3), 'linteaux_sable_m3': round(vl * DOS['sable_m3'], 3), 'linteaux_gravier_m3': round(vl * DOS['gravier_m3'], 3)})
    pc, ps, pg_ = v_pdt * PERTE * DOS['ciment_t'], v_pdt * PERTE * DOS['sable_m3'], v_pdt * PERTE * DOS['gravier_m3']
    out.update({'plateau_ciment_t': round(pc, 3), 'plateau_sable_m3': round(ps, 3), 'plateau_gravier_m3': round(pg_, 3)})
    out['gravier_total_m3'] = round(out['linteaux_gravier_m3'] + pg_, 2)
    # enduit ciment dosé à 350 (base de prix : END par m2 de mur, ENDP par m2 de plafond), les 2 faces des murs
    # + éléments neufs : bac (parois intérieures 2.14 + extérieures 1.19 + dessus 0.42), 6 pieds du plan de travail (6.48), plateau (dessous 5.29 + chants 0.88),
    # faces des poutres neuves au-dessus des murs (2 x h x longueur)
    s_bac_e = 2.136 + 1.188 + 0.423
    s_pdt_e = 6 * (0.15 * 0.80 + 2 * 0.60 * 0.80) + 5.286 + 0.881
    s_poutres_e = sum((2 * hh * (1.26 if nm == 'T6' else longueur_libre(a_, b_) - (C if nm == 'T3' else 0))) for nm, a_, b_, bb, hh, note in POUTRES)
    out.update({'enduit_bac_m2': round(s_bac_e, 2), 'enduit_plan_travail_m2': round(s_pdt_e, 2), 'enduit_poutres_m2': round(s_poutres_e, 2)})
    sm, sp = (2 * net + s_bac_e + s_pdt_e + s_poutres_e) * PERTE, (25.50 + 3.59) * PERTE
    out.update({'enduit_murs_m2': round(sm, 1), 'enduit_plafond_m2': round(sp, 1),
                'enduit_ciment_t': round(sm * 0.0077 + sp * 0.0063, 2), 'enduit_sable_m3': round(sm * 0.0242 + sp * 0.0198, 2)})
    out['ciment_total_t'] = round(out['mortier_ciment_t'] + out['linteaux_ciment_t'] + out['enduit_ciment_t'] + pc, 2)
    out['ciment_total_sacs'] = int(-(-out['ciment_total_t'] / SAC // 1))
    out['sable_total_m3'] = round(out['mortier_sable_m3'] + out['linteaux_sable_m3'] + out['enduit_sable_m3'] + ps, 2)
    return out


def page_maco(doc, q, m):
    pg = doc.new_page(width=841.92, height=1190.52)
    txt(pg, 50, 60, 'MBAO - TERRASSE : maçonnerie (agglos creux de 15)', 15, bold=True)
    txt(pg, 50, 78, 'Projet Mohamed BADIANE - D&F ENGINEERING - indice A - 04/12/26 - mètres - majoration 10 %', 8.5, GRI)
    y = 110
    def ligne(cols, bold=False, h=15, fond=None):
        nonlocal y
        if fond: pg.draw_rect(pymupdf.Rect(50, y - 11, 792, y + 4), color=None, fill=fond)
        x = 54
        for w, c in cols:
            txt(pg, x, y, str(c), 8.5, bold=bold); x += w
        y += h
    ligne([(280, 'MURS NEUFS (épaisseur 0.15)'), (70, 'long.'), (70, 'haut.'), (80, 'brute m2'), (80, 'ouvert. m2'), (80, 'nette m2')], True, fond=(0.9, 0.9, 0.9))
    for w in q['murs']: ligne([(280, w['nom']), (70, f"{w['L']:.2f}"), (70, f"{w['h']:.2f}"), (80, f"{w['S_brute']:.2f}"), (80, f"{w['ouvertures']:.2f}"), (80, f"{w['S_nette']:.2f}")])
    ligne([(280, 'TOTAL'), (70, ''), (70, ''), (80, f"{q['S_brute']:.2f}"), (80, f"{q['S_ouvertures']:.2f}"), (80, f"{q['S_nette']:.2f}")], True); y += 10
    pg.draw_rect(pymupdf.Rect(50, y - 12, 792, y + 192), color=NOI, fill=(1, 1, 0.85), width=0.8)
    ligne([(330, f"AGGLOS CREUX 15x20x40 : {q['agglos_commande']} u à commander (net {q['agglos_nets']} + 10 %)")], True, h=19)
    ligne([(330, f"  dont contour du bac (2 rangs, h 0.40) {q['S_bac']:.2f} m2 et 6 pieds du plan de travail {q['S_pieds']:.2f} m2 (hypothèse à valider)")], False, h=17)
    ligne([(330, f"PLATEAU du plan de travail en L, béton armé 8 cm, 5.29 m2 : {q['plateau_m3_commande']:.2f} m3 -> ciment {q['plateau_ciment_t']:.2f} t, sable {q['plateau_sable_m3']:.2f} m3, gravier {q['plateau_gravier_m3']:.2f} m3 (fer à ajouter)")], True, h=19)
    ligne([(330, f"MORTIER des joints : ciment {q['mortier_ciment_t']:.2f} t ; sable {q['mortier_sable_m3']:.2f} m3")], True, h=19)
    ligne([(330, f"LINTEAUX béton 15x20 ({q['linteaux_ml']:.1f} ml) : {q['linteaux_m3_commande']:.2f} m3 -> ciment {q['linteaux_ciment_t']:.2f} t, sable {q['linteaux_sable_m3']:.2f} m3, gravier {q['linteaux_gravier_m3']:.2f} m3")], True, h=19)
    ligne([(330, f"ENDUIT ciment dosé à 350 (murs 2 faces, bac, plan de travail, poutres) {q['enduit_murs_m2']:.0f} m2 + plafond {q['enduit_plafond_m2']:.0f} m2 -> ciment {q['enduit_ciment_t']:.2f} t ; sable {q['enduit_sable_m3']:.2f} m3")], True, h=19)
    ligne([(330, f"CIMENT en plus de la structure : {q['ciment_total_t']:.2f} t = {q['ciment_total_sacs']} sacs ; SABLE en plus : {q['sable_total_m3']:.2f} m3")], True, h=19); y += 22
    ligne([(330, f"TOTAL GÉNÉRAL structure + maçonnerie : ciment {m['ciment_t'] + q['ciment_total_t']:.2f} t ({m['ciment_sacs_50kg'] + q['ciment_total_sacs']} sacs) ; sable {m['sable_m3'] + q['sable_total_m3']:.2f} m3 ; gravier {m['gravier_m3'] + q['gravier_total_m3']:.2f} m3")], True, h=22)
    for s in ('HYPOTHÈSES', '- Hauteur de mur = 3.40 (terrasse +10.65 à dalle haute +14.05) moins la hauteur de la poutre qui couvre le mur.',
              '- Longueurs libres entre nus des poteaux ; ouvertures déduites : fenêtre cuisine 2.00 x 1.25, fenêtre toilette 1.00 x 0.60, deux portes 0.95 x 2.20.',
              '- Base de prix de l\'atelier (AGC) par m2 : 13.1 agglos, 0.006 t de ciment, 0.022 m3 de sable (mortier dosé à 300, joints et casse compris).',
              '- Linteaux : 15x20, ouverture + 0.20 d\'appui de chaque côté. Aciers des linteaux exclus (le fer est acheté).',
              '- Enduit : 2 faces des murs, bac (intérieur, extérieur, dessus), pieds et plateau du plan de travail, faces des poutres, plafond des 2 dalles ; base de prix END et ENDP.',
              '- Non comptés : chape de pose et enduit de sol, tableaux de baies (compris dans les murs).',
              '- Sont exclus : chape, carrelage, étanchéité, acrotère, escalier et murs de l\'ESC (hors cuisine et toilette), cloisons intérieures.',
              '- Le mur sud de la cuisine (axe E) est aussi le mur nord de l\'ESC : compté une seule fois, côté cuisine.'):
        y += 4; txt(pg, 54, y, s, 8.5 if s[0] != 'H' else 10, bold=(s[0] == 'H')); y += 14

# ----------------------------------------------------------------------------- dessin
def rect_beam(pg, a, b, e=0.15, color=MAG, width=0.9, fill=None):
    (xa, ya), (xb, yb) = pt(*a), pt(*b)
    r = pymupdf.Rect(X(min(xa, xb) - e / 2), Y(min(ya, yb) - e / 2), X(max(xa, xb) + e / 2), Y(max(ya, yb) + e / 2))
    pg.draw_rect(r, color=color, fill=fill, width=width)


def txt(pg, x, y, s, size=7, color=NOI, rot=0, bold=False):
    pg.insert_text((x, y), s, fontsize=size, color=color, rotate=rot, fontname='hebo' if bold else 'helv')


def plan(pg):
    # dalles : lignes de nervures (jaune) sens nord-sud, entraxe 0.50
    for nom, xa, xb, ya, yb in (('N7', 0.075, 5.43 - 0.075, 0.075, 4.98 - 0.075), ('N8', 5.43 + 0.075, 8.425 - 0.075, 3.57 + 0.075, 4.98 - 0.075)):
        x = xa + 0.25
        while x < xb:
            pg.draw_line((X(x), Y(ya)), (X(x), Y(yb)), color=JAU, width=0.7); x += ENTRAXE
    # poutres neuves (magenta, fond blanc léger) puis poteaux
    for nom, a, b, bb, hh, note in POUTRES:
        rect_beam(pg, a, b)
    for nom, nx, ny, etat in POTEAUX:
        x, y = pt(nx, ny)
        if etat in ('neuf', 'réalisé'):
            pg.draw_rect(pymupdf.Rect(X(x - C / 2), Y(y - C / 2), X(x + C / 2), Y(y + C / 2)), color=ROU, fill=ROU if etat == 'neuf' else (1, 0.6, 0.6), width=0.8)
    # libellés
    txt(pg, X(1.2), Y(0) - 9, 'T1 (15X60) NEUF', 7)
    txt(pg, X(0) - 4, Y(2.2), 'T2 (15X40) NEUF', 7, rot=90)
    txt(pg, X(5.43) + 12, Y(1.0), 'T3 (15X40) NEUF', 7, rot=90)
    txt(pg, X(5.43) + 40, Y(3.57) - 8, 'T4 (15X30) NEUF', 7)
    txt(pg, X(5.43) + 40, Y(4.98) + 16, 'T5 (15X40) NEUF', 7)
    txt(pg, X(8.425) + 11, Y(4.3), 'T6 (15X50)', 7, rot=90)
    txt(pg, X(1.55), Y(2.3), '20+4  N7', 11, bold=True); txt(pg, X(1.55), Y(2.3) + 12, 'CUISINE  5.28 x 4.83', 8)
    txt(pg, X(5.43) + 28, Y(4.4), '12+4  N8', 7.5, bold=True); txt(pg, X(5.43) + 28, Y(4.4) + 9, 'TOILETTE', 6.5)
    for nom, nx, ny, etat in POTEAUX:
        x, y = pt(nx, ny)
        lab = {'neuf': 'K0 15/15', 'réalisé': 'K 15/15 réalisé'}.get(etat)
        if lab and etat == 'neuf':
            dx = {'F3': -62, 'F4': 6, 'E4': 6}[nom]; dy = {'F3': -10, 'F4': -8, 'E4': 14}[nom]
            txt(pg, X(x) + dx, Y(y) + dy, f'{nom}  {lab}', 6.5, ROU)
    txt(pg, X(0) - 6, Y(0) - 22, 'G1 réalisé', 6.5, ROU); txt(pg, X(5.43) - 14, Y(0) - 22, 'G3 réalisé', 6.5, ROU)
    # côtes
    pg.draw_line((X(0.075), Y(0) - 14), (X(5.355), Y(0) - 14), color=ROU, width=0.5); txt(pg, X(2.5), Y(0) - 16, '528', 7, ROU)
    pg.draw_line((X(8.425) + 30, Y(3.645)), (X(8.425) + 30, Y(4.905)), color=ROU, width=0.5); txt(pg, X(8.425) + 33, Y(4.3), '126', 7, ROU, rot=90)
    pg.draw_line((X(5.505), Y(5.2) + 6), (X(8.35), Y(5.2) + 6), color=ROU, width=0.5); txt(pg, X(6.5), Y(5.2) + 15, '285', 7, ROU)
    # légende et notes (zone libre sous l'édicule)
    bx = pymupdf.Rect(214, 640, 538, 940); pg.draw_rect(bx, color=NOI, fill=(1, 1, 1), width=0.6)
    L = [('LÉGENDE', 9, True),
         ('Poteau neuf K0 15/15 (rouge plein) : F3, F4, E4', 7, False), ('Poteau déjà réalisé (rose) : G1, G3 (fond de la cuisine)', 7, False),
         ('Édicule réalisé (tracé d\'origine) : E1, E3, X1 à X4, dalle N6 12+4', 7, False), ('Poutre neuve (magenta) T1 à T6', 7, False),
         ('Lignes jaunes : sens des nervures (entraxe 0.50)', 7, False), ('', 6, False),
         ('NOTES (hypothèses à viser par l\'ingénieur)', 8, True),
         ('1. Plan établi sur le coffrage D&F (PH ETAGE et EDICULE) : mêmes axes.', 6.5, False),
         ('2. Dalle haute au niveau de l\'édicule +14.05 ; poteaux H 3.00 (terrasse +10.65).', 6.5, False),
         ('3. Dalle cuisine 20+4 comme N5 ; toilette 12+4 comme N4 / N6 ; nervures N-S.', 6.5, False),
         ('4. Poutres confirmées par le client : T1 15x60, T2 15x40, T3 15x40, T4 15x30, T5 15x40, T6 15x50.', 6.5, False),
         ('5. E4 repose sur la poutre B18 (15x50) du plancher bas : à contrôler.', 6.5, False),
         ('6. Seuls G1 et G3 sont réalisés ; F3, F4, E4 sont à réaliser.', 6.5, False),
         ('7. Aciers : déjà achetés ; plan de ferraillage non fourni ici.', 6.5, False),
         ('8. Dimensions en mètres. Dessiné d\'après l\'APS : aucune vérification BAEL signée.', 6.5, False)]
    y = 654
    for s, sz, b in L:
        txt(pg, 222, y, s, sz, NOI, bold=b); y += sz + 6.5


def cartouche(pg, src):
    # titre : recouvrir « COFFRAGE EDICULE » et écrire le nouveau titre
    for r in src.search_for('COFFRAGE EDICULE'):
        pg.draw_rect(r + (-1, -1, 1, 1), color=None, fill=(1, 1, 1))
        txt(pg, r.x0, r.y1 - 1.5, 'COFFRAGE TERRASSE', 10.5)
        txt(pg, r.x0, r.y1 + 11, 'continuité : cuisine + toilette', 8)
    for w in src.get_text('words'):
        if w[4] == 'Indice': ix, iy = w[0], w[3]
    txt(pg, ix + 2, iy + 12, 'A', 8); txt(pg, ix + 36, iy + 12, '04/12/26', 7)
    txt(pg, 300, 82, 'TERRASSE  +10.65  -  structure de la continuité (neuf en couleur)', 8.5, GRI)


def page_metre(doc, m):
    pg = doc.new_page(width=841.92, height=1190.52)
    txt(pg, 50, 60, 'MBAO - STRUCTURE TERRASSE : métré du béton et hypothèses', 15, bold=True)
    txt(pg, 50, 78, 'Projet Mohamed BADIANE - D&F ENGINEERING - indice A - 04/12/26 - mètres', 8.5, GRI)
    y = 110
    def ligne(cols, bold=False, h=15, fond=None):
        nonlocal y
        if fond: pg.draw_rect(pymupdf.Rect(50, y - 11, 792, y + 4), color=None, fill=fond)
        x = 54
        for w, c in cols:
            txt(pg, x, y, str(c), 8.5, bold=bold); x += w
        y += h
    ligne([(160, 'POTEAUX NEUFS'), (90, 'section'), (90, 'hauteur'), (90, 'volume m3')], True, fond=(0.9, 0.9, 0.9))
    for p in m['poteaux']: ligne([(160, p['nom']), (90, '0.15 x 0.15'), (90, f"{p['H']:.2f}"), (90, f"{p['m3']:.3f}")])
    ligne([(160, 'Total poteaux'), (90, ''), (90, ''), (90, f"{m['poteaux_m3']:.3f}")], True); y += 6
    ligne([(160, 'POUTRES NEUVES'), (90, 'section'), (90, 'L libre (m)'), (90, 'volume m3'), (300, 'rôle')], True, fond=(0.9, 0.9, 0.9))
    for p in m['poutres']: ligne([(160, p['nom']), (90, f"0.15 x {p['h']:.2f}"), (90, f"{p['L']:.2f}"), (90, f"{p['m3']:.3f}"), (300, p['note'][:62])])
    ligne([(160, 'Total poutres'), (90, ''), (90, ''), (90, f"{m['poutres_m3']:.3f}")], True); y += 6
    ligne([(160, 'DALLES (nervures + table)'), (90, 'épaisseur'), (90, 'surface m2'), (90, 'm3 / m2'), (90, 'volume m3')], True, fond=(0.9, 0.9, 0.9))
    for p in m['dalles']: ligne([(160, p['nom']), (90, p['epaisseur']), (90, f"{p['S']:.2f}"), (90, f"{p['m3_par_m2']:.3f}"), (90, f"{p['m3']:.3f}")])
    ligne([(160, 'Total dalles'), (90, ''), (90, ''), (90, ''), (90, f"{m['dalles_m3']:.3f}")], True); y += 12
    pg.draw_rect(pymupdf.Rect(50, y - 12, 792, y + 92), color=NOI, fill=(1, 1, 0.85), width=0.8)
    ligne([(330, f"BÉTON NET : {m['beton_net_m3']:.2f} m3   ->   À COMMANDER (+10 %) : {m['beton_commande_m3']:.2f} m3")], True, h=19)
    ligne([(330, f"CIMENT : {m['ciment_t']:.2f} t = {m['ciment_sacs_50kg']} sacs de 50 kg")], True, h=19)
    ligne([(330, f"SABLE : {m['sable_m3']:.2f} m3  (livraison par 4 m3 : 1 camion)")], True, h=19)
    ligne([(330, f"GRAVIER : {m['gravier_m3']:.2f} m3  (livraison par 4 m3 : 1 camion)")], True, h=19)
    ligne([(330, f"Hourdis : {m['hourdis']} (0.20 x 0.40, 10 / m2, +10 %) - hors demande, pour mémoire")], False, h=17); y += 14
    for s in ('HYPOTHÈSES DU MÉTRÉ',
              '- Béton dosé à 350 kg/m3 : par m3, 0,35 t de ciment + 0,40 m3 de sable + 0,80 m3 de gravier (base de prix de l\'atelier).',
              '- Poutres comptées en b x h x longueur libre entre nus des poteaux (légère surestimation : la table de compression est comptée avec les dalles).',
              '- Dalles : table de compression 4 cm + nervures 10 cm de large, entraxe 0.50, hauteur du hourdis (20 ou 12 cm).',
              '- Poteaux : 3.00 de béton (terrasse +10.65 jusqu\'au dessous des poutres +13.65) ; niveau de dalle haute = niveau de l\'édicule +14.05 (hypothèse).',
              '- Sont exclus : poteaux G1 et G3 (déjà coulés), édicule (réalisé), acier (déjà acheté), maçonnerie, enduits, chape, étanchéité, coffrage et étaiement.',
              '- Sable et gravier aussi pour les enduits et la chape : prévoir en plus (non compris ici).'):
        txt(pg, 54, y, s, 8.5 if s[0] != 'H' else 10, bold=(s[0] == 'H')); y += 15
    y += 8
    for s in ('POINTS À CONFIRMER PAR L\'INGÉNIEUR (aucun calcul BAEL signé dans ce document)',
              '1. Poteau E4 posé sur la poutre B18 (15x50) du plancher bas : accord et ferraillage d\'attente.',
              '2. Niveau de dalle haute (+14.05 supposé, comme l\'édicule) : donne la hauteur des poteaux (3.00).',
              '3. Poutres, dalles et poteaux G1, G3 : données du client du 04/12 ; le toit sera-t-il accessible ?'):
        txt(pg, 54, y, s, 8.5 if s[0] != 'P' else 10, bold=(s[0] == 'P')); y += 15


def construire():
    src = pymupdf.open(SRC)[PG_EDI]
    sdoc = pymupdf.open(SRC)
    doc = pymupdf.open(); pg = doc.new_page(width=src.rect.width, height=src.rect.height)
    pg.show_pdf_page(pg.rect, sdoc, PG_EDI)
    plan(pg); cartouche(pg, src)
    m = metre(); page_metre(doc, m); q = maconnerie(); page_maco(doc, q, m); m['maconnerie'] = q
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT); json.dump(m, open(OUTJ, 'w'), ensure_ascii=False, indent=1)
    return m


def controler(m):
    err = []
    assert abs(5.28 * 4.83 - 25.50) < 0.01
    if abs(AX[3] - 5.43) > 0.001 or abs(AY['E'] - 4.98) > 0.001: err.append('axes')
    # recomptage indépendant (m3) à la main
    chk = 3 * 0.15 * 0.15 * 3.0 + 0.15 * (0.6 * 5.28 + 0.4 * 4.83 + 0.4 * (4.83 - 0.15) + 0.3 * 2.85 + 0.4 * 2.85 + 0.5 * 1.26) \
        + 25.5 * (0.04 + 0.1 * 0.20 / 0.5) + 3.591 * (0.04 + 0.1 * 0.12 / 0.5)
    if abs(chk - m['beton_net_m3']) > 0.02: err.append(f'recompte {chk:.3f} <> {m["beton_net_m3"]}')
    return err


if __name__ == '__main__':
    m = construire(); e = controler(m)
    print(json.dumps({k: m[k] for k in ('poteaux_m3', 'poutres_m3', 'dalles_m3', 'beton_net_m3', 'beton_commande_m3', 'ciment_t', 'ciment_sacs_50kg', 'sable_m3', 'gravier_m3', 'hourdis')}, ensure_ascii=False))
    print(json.dumps(m['maconnerie'], ensure_ascii=False)); print('contrôles :', 'OK' if not e else e); sys.exit(1 if e else 0)
