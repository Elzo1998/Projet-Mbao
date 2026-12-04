"""MBAO - CARRELAGE TERRASSE : cuisine, toilette, bac lessive / vaisselle, terrasse réduite (C-017).

python3 -I projet/metre/carrelage_terrasse.py -> projet/livrables/MBAO_Carrelage_toilette_cuisine_terrasse.xlsx

Désignations et prix unitaires = devis second oeuvre de base du projet (photo du client 04/12) : grès cérame 60x60 14 500, plinthes 3 500,
faïence 60x60 14 500, antidérapant 60x60 13 000. Quantités = surfaces nettes x 1.10 (comme le devis : terrasse 92.53 x 1.10 = 101.78).
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'livrables', 'MBAO_Carrelage_toilette_cuisine_terrasse.xlsx')
MAJ = 1.10
PU_GRES, PU_PLINTHE, PU_FAIENCE, PU_ANTI, PU_PLINTHE_ANTI = 14500, 3500, 14500, 13000, 3500

# ------------------------------------------------------------------ calculs (m, m2) : une ligne = (libellé, formule texte, valeur)
# cuisine : faces intérieures (hauteur = 3.40 - poutre qui couvre, voir maçonnerie) ; ouvertures déduites ; tableaux ajoutés
C_N, C_W, C_E, C_S = 5.28 * 2.80, 4.83 * 3.00, 4.83 * 3.00 - 2.00 * 1.25, 5.28 * 3.00 - 0.95 * 2.20
C_TAB = 0.15 * (2 * 1.25 + 2.00) + 0.15 * (2 * 2.20 + 0.95)
CUIS_FAI = C_N + C_W + C_E + C_S + C_TAB
# plan de travail en L (prof. 0.60, h 0.90, plateau BA 0.08) : branche nord 5.28, branche est 3.53 de la face nord du plan au frigo
PT_DESSUS = 5.28 * 0.60 + 3.53 * 0.60
PT_DESSOUS = PT_DESSUS
PT_LAT = (4.68 + 3.53 + 0.60) * 0.10                  # chants avant (4.68 + 3.53) + bout côté frigo 0.60, épaisseur 0.10 avec le carreau
NB_PIEDS, PIED = 6, (0.15, 0.60, 0.80)
PT_PIEDS = NB_PIEDS * (PIED[0] * PIED[2] + 2 * PIED[1] * PIED[2])
PT_TOT = PT_DESSUS + PT_DESSOUS + PT_LAT + PT_PIEDS
# toilette : 2.85 x 1.26, faces intérieures N 3.10, E 2.90, S 3.00, O 3.00
T_FAI = (2.85 * 3.10 - 1.00 * 0.60) + 1.26 * 2.90 + (2.85 * 3.00 - 0.95 * 2.20) + 1.26 * 3.00 + 0.15 * (2 * 0.60 + 1.00) + 0.15 * (2 * 2.20 + 0.95)
# bac 1.87 x 1.10, h 0.40, contour 15 : côtés sud et ouest neufs ; intérieur 1.72 x 0.95
BAC_FOND = 1.72 * 0.95
BAC_INT = 2 * (1.72 + 0.95) * 0.40
BAC_DESSUS = (1.87 + 0.95) * 0.15
BAC_EXT = (1.87 + 1.10) * 0.40
BAC_TOT = BAC_FOND + BAC_INT + BAC_DESSUS + BAC_EXT
# terrasse réduite : 62.93 (relevé indice C) moins l'emprise du bac 1.87 x 1.10 ; plinthes : périmètre 34.84 moins mur sud de la toilette (2.85, porte + bac) et porte de l'ESC 0.95
TERR_ANCIENNE, TERR_NOUVELLE, BAC_EMPRISE = 92.53, 62.93, 1.87 * 1.10
TERR_NETTE = TERR_NOUVELLE - BAC_EMPRISE
TERR_PLINTHE = 34.84 - 2.85 - 0.95

D_CUIS_SOL, T_SOL = 25.50, 3.59


def q(v): return round(v * MAJ, 2)


LIGNES = [  # (section, n°, désignation, unité, net, prix unitaire, observation)
    ('IV-A  TERRASSE (réduite : cuisine, toilette et bac retirés)', None),
    ('IV.1', 'F/P de carreaux 60 x 60 type grès cérame (palier de l\'escalier, inchangé)', 'm²', 12.71 / MAJ, PU_GRES, 'quantité du devis de base conservée'),
    ('IV.2', 'F/P de plinthes assorties en grès cérame (palier de l\'escalier, inchangé)', 'ml', 16.42 / MAJ, PU_PLINTHE, 'quantité du devis de base conservée'),
    ('IV.3', 'F/P Carreaux antidérapant 60 x 60 pour sol terrasse', 'm²', TERR_NETTE, PU_ANTI, 'était 101.78 (92.53 net) ; 62.93 - 2.06 (bac)'),
    ('IV.4', 'F/P de plinthes antidérapant pour sol terrasse', 'ml', TERR_PLINTHE, PU_PLINTHE_ANTI, 'était 61.19 ; 34.84 - 2.85 - 0.95'),
    ('IV-B  CUISINE DE LA TERRASSE', None),
    ('IV.5', 'F/P Carreaux antidérapant 60 x 60 pour sol cuisine (motif cuisine)', 'm²', D_CUIS_SOL, PU_ANTI, '5.28 x 4.83'),
    ('IV.6', 'F/P Carreaux faïence 60 x 60 sur murs de la cuisine, pleine hauteur (motif cuisine)', 'm²', CUIS_FAI, PU_FAIENCE, '4 murs, ouvertures déduites, tableaux compris ; pas de plinthe'),
    ('IV.7', 'F/P Carreaux faïence 60 x 60 (même motif) sur plan de travail en L en béton armé et maçonnerie : face haute', 'm²', PT_DESSUS, PU_FAIENCE, 'L : 5.28 + 3.53 de développé x 0.60'),
    ('IV.8', 'F/P Carreaux faïence 60 x 60 (même motif) sur plan de travail : face basse', 'm²', PT_DESSOUS, PU_FAIENCE, 'sous le plateau'),
    ('IV.9', 'F/P Carreaux faïence 60 x 60 (même motif) sur plan de travail : faces latérales (chants)', 'm²', PT_LAT, PU_FAIENCE, '8.81 ml x 0.10'),
    ('IV.10', 'F/P Carreaux faïence 60 x 60 (même motif) sur plan de travail : pieds en maçonnerie', 'm²', PT_PIEDS, PU_FAIENCE, '6 pieds 0.15 x 0.60 x 0.80, 3 faces visibles'),
    ('IV-C  TOILETTE DE LA TERRASSE', None),
    ('IV.11', 'F/P Carreaux antidérapant 60 x 60 pour sol toilette, douche en pente comprise (motif toilette)', 'm²', T_SOL, PU_ANTI, '2.85 x 1.26'),
    ('IV.12', 'F/P Carreaux faïence 60 x 60 sur murs de la toilette, pleine hauteur (autre motif)', 'm²', T_FAI, PU_FAIENCE, '4 murs, ouvertures déduites, tableaux compris ; pas de plinthe'),
    ('IV-D  BAC LESSIVE / VAISSELLE (1.87 x 1.10, h 0.40)', None),
    ('IV.13', 'F/P Carreaux antidérapant 60 x 60 pour bac lessive / vaisselle : fond', 'm²', BAC_FOND, PU_ANTI, 'intérieur 1.72 x 0.95'),
    ('IV.14', 'F/P Carreaux antidérapant 60 x 60 pour bac : parois intérieures et dessus du contour', 'm²', BAC_INT + BAC_DESSUS, PU_ANTI, 'parois 5.34 ml x 0.40 + dessus 0.15'),
    ('IV.15', 'F/P Carreaux antidérapant 60 x 60 pour bac : faces extérieures du contour', 'm²', BAC_EXT, PU_ANTI, 'sud 1.87 + ouest 1.10, h 0.40'),
]


def construire():
    wb = Workbook(); ws = wb.active; ws.title = 'CARRELAGE'
    th = Side(style='thin'); B = Border(left=th, right=th, top=th, bottom=th)
    GR, GRIS = PatternFill('solid', fgColor='D9D9D9'), PatternFill('solid', fgColor='EFEFEF')
    ws['A1'] = 'PROJET DE CONSTRUCTION D\'UN BATIMENT RDC +2 ETAGE A USAGE'; ws['A1'].font = Font(bold=True, italic=True, size=13)
    ws['A2'] = 'DEVIS QUANTITATIF ET ESTIMATIF SECOND ŒUVRE - CARRELAGE TERRASSE : cuisine, toilette, bac (indice A du 04/12/2026)'; ws['A2'].font = Font(bold=True)
    ws['A3'] = 'Quantités = surfaces nettes + 10 %. P.U du devis de base. Le sous-total remplace celui de « CARRELAGE TERRASSE » (IV) du devis.'
    ws['A3'].font = Font(italic=True, size=9)
    for c, t in enumerate(('N°', 'DESIGNATION DES OUVRAGES', 'U', 'Q', 'P.U', 'P.T', 'OBSERVATION'), 1):
        x = ws.cell(row=5, column=c, value=t); x.font = Font(bold=True); x.fill = GR; x.border = B; x.alignment = Alignment(horizontal='center')
    r = 6; premiere = None; sous = []
    for L in LIGNES:
        if L[1] is None:
            ws.cell(row=r, column=1, value='IV'); ws.cell(row=r, column=2, value=L[0]).font = Font(bold=True)
            for c in range(1, 8): ws.cell(row=r, column=c).fill = GRIS; ws.cell(row=r, column=c).border = B
            r += 1; continue
        n, des, u, net, pu, obs = L
        vals = (n, des, u, q(net), pu, None, obs)
        for c, v in enumerate(vals, 1):
            x = ws.cell(row=r, column=c, value=v); x.border = B
            if c == 2: x.alignment = Alignment(wrap_text=True, vertical='center')
        ws.cell(row=r, column=6, value=f'=ROUND(D{r}*E{r},0)').border = B
        for c in (5, 6): ws.cell(row=r, column=c).number_format = '# ##0'
        ws.cell(row=r, column=4).number_format = '0.00'
        sous.append(r); r += 1
    ws.cell(row=r, column=2, value='SOUS TOTAL CARRELAGE TERRASSE (IV) NOUVEAU').font = Font(bold=True)
    ws.cell(row=r, column=6, value='=SUM(' + ','.join(f'F{i}' for i in sous) + ')').font = Font(bold=True)
    ws.cell(row=r, column=6).number_format = '# ##0" CFA"'
    for c in range(1, 8): ws.cell(row=r, column=c).border = B
    r += 1
    ws.cell(row=r, column=2, value='Ancien sous-total terrasse du devis de base'); ws.cell(row=r, column=6, value=1779058).number_format = '# ##0" CFA"'
    r += 1
    ws.cell(row=r, column=2, value='Variation (+ = hausse)').font = Font(bold=True); ws.cell(row=r, column=6, value=f'=F{r-2}-F{r-1}').number_format = '# ##0" CFA"'
    for col, w in zip('ABCDEFG', (8, 78, 6, 10, 10, 14, 52)): ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A6'

    # ---- feuille calcul
    w2 = wb.create_sheet('CALCUL')
    rows = [('Détail des surfaces (m, m²) - base du plan terrasse indice C et du métré maçonnerie', ''),
            ('CUISINE - faïence murs', ''),
            ('mur nord 5.28 x 2.80 (sous poutre 15x60)', C_N), ('mur ouest 4.83 x 3.00', C_W), ('mur est 4.83 x 3.00 - fenêtre 2.00 x 1.25', C_E),
            ('mur sud 5.28 x 3.00 - porte 0.95 x 2.20', C_S), ('tableaux fenêtre et porte (épaisseur 0.15)', C_TAB), ('total net', CUIS_FAI),
            ('CUISINE - plan de travail en L (béton armé 8 cm + pieds en maçonnerie 15)', ''),
            ('face haute (5.28 + 3.53) x 0.60', PT_DESSUS), ('face basse (identique)', PT_DESSOUS), ('chants avant (4.68 + 3.53 + 0.60) x 0.10', PT_LAT),
            (f'pieds : {NB_PIEDS} x (0.15 x 0.80 + 2 x 0.60 x 0.80)', PT_PIEDS), ('total plan de travail', PT_TOT),
            ('TOILETTE - faïence murs', ''), ('4 murs pleine hauteur - ouvertures + tableaux', T_FAI),
            ('BAC', ''), ('fond 1.72 x 0.95', BAC_FOND), ('parois intérieures 5.34 x 0.40', BAC_INT), ('dessus du contour (1.87 + 0.95) x 0.15', BAC_DESSUS), ('faces extérieures (1.87 + 1.10) x 0.40', BAC_EXT), ('total bac', BAC_TOT),
            ('TERRASSE', ''), ('terrasse du plan d\'origine', TERR_ANCIENNE), ('terrasse indice C (cuisine, toilette retirées)', TERR_NOUVELLE), ('emprise du bac 1.87 x 1.10', BAC_EMPRISE),
            ('terrasse nette carrelée', TERR_NETTE), ('plinthes terrasse nettes (34.84 - 2.85 - 0.95)', TERR_PLINTHE),
            ('Majoration appliquée aux quantités du devis', MAJ)]
    for i, (a, b) in enumerate(rows, 1):
        w2.cell(row=i, column=1, value=a); c = w2.cell(row=i, column=2, value=b if b != '' else None)
        if isinstance(b, float): c.number_format = '0.000'
        if b == '': w2.cell(row=i, column=1).font = Font(bold=True)
    w2.column_dimensions['A'].width = 80; w2.column_dimensions['B'].width = 12
    # ---- feuille hypothèses
    w3 = wb.create_sheet('HYPOTHESES')
    for i, t in enumerate(['HYPOTHÈSES À VALIDER',
                           '1. Plan de travail : hauteur finie 0.90, plateau en béton armé de 8 cm, 6 pieds en agglos de 15 (0.60 de profondeur, 0.80 de haut) : conception pas encore validée par le client.',
                           '2. Faïence pleine hauteur sur tous les murs de la cuisine et de la toilette : aucune plinthe ; hauteur = 3.40 moins la poutre qui couvre le mur.',
                           '3. Bac : 2 rangs d\'agglos (h 0.40), contour de 15 sur les côtés sud et ouest seulement (nord = mur de la toilette, est = mur extérieur) ; tout l\'intérieur, le dessus et l\'extérieur du contour carrelés en antidérapant.',
                           '4. Terrasse : les 2 lignes grès cérame IV.1 et IV.2 (12.71 m² et 16.42 ml, palier de l\'escalier) sont conservées ; seuls le sol antidérapant et ses plinthes diminuent.',
                           '5. Prix unitaires du devis de base ; faïence de la toilette (autre motif) au même prix de 14 500 : à confirmer avec le fournisseur.',
                           '6. Colle, joints, ciment-colle et chape de pose : compris dans le prix « F/P » ; non comptés séparément. Peinture : non demandée.',
                           '7. Aucune vérification BAEL ni du fournisseur : document de métré établi sur le plan indice C.'], 1):
        w3.cell(row=i, column=1, value=t).font = Font(bold=(i == 1)); w3.cell(row=i, column=1).alignment = Alignment(wrap_text=True)
    w3.column_dimensions['A'].width = 150
    os.makedirs(os.path.dirname(OUT), exist_ok=True); wb.save(OUT)
    return {k: round(v, 2) for k, v in dict(cuisine_faience=CUIS_FAI, plan_travail=PT_TOT, toilette_faience=T_FAI, bac=BAC_TOT, terrasse=TERR_NETTE).items()}


OUT2 = OUT.replace('Carrelage_toilette_cuisine_terrasse', 'Carrelage_par_type_de_carreau')


def par_type():
    """Regroupement par type de carreau (quantités globales, +10 %) et réduction de la terrasse."""
    g = lambda *ns: round(sum(q(x) for x in ns), 2)
    TYPES = [
        ('Sol cuisine', 'Carreaux antidérapant 60 x 60, motif cuisine', 'm²', g(D_CUIS_SOL), PU_ANTI, 'sol de la cuisine'),
        ('Sol toilette', 'Carreaux antidérapant 60 x 60, motif toilette (douche en pente comprise)', 'm²', g(T_SOL), PU_ANTI, 'sol de la toilette'),
        ('Faïence cuisine + plan de travail (carreau identique)', 'Carreaux faïence 60 x 60, motif cuisine', 'm²', g(CUIS_FAI, PT_DESSUS, PT_DESSOUS, PT_LAT, PT_PIEDS), PU_FAIENCE,
         f'murs {q(CUIS_FAI):.2f} + plan de travail {g(PT_DESSUS, PT_DESSOUS, PT_LAT, PT_PIEDS):.2f} (haut, bas, chants, pieds)'),
        ('Bac lessive / vaisselle', 'Carreaux antidérapant 60 x 60, motif bac', 'm²', g(BAC_TOT), PU_ANTI, 'fond, parois, dessus et faces extérieures du contour'),
        ('Faïence toilette', 'Carreaux faïence 60 x 60, autre motif', 'm²', g(T_FAI), PU_FAIENCE, 'murs pleine hauteur'),
        ('Terrasse réduite : sol', 'Carreaux antidérapant 60 x 60 pour sol terrasse', 'm²', g(TERR_NETTE), PU_ANTI, 'terrasse 62.93 - bac 2.06'),
        ('Terrasse réduite : plinthes', 'Plinthes antidérapant pour sol terrasse', 'ml', g(TERR_PLINTHE), PU_PLINTHE_ANTI, 'périmètre 34.84 - 2.85 - 0.95')]
    wb = Workbook(); ws = wb.active; ws.title = 'PAR TYPE DE CARREAU'
    th = Side(style='thin'); B = Border(left=th, right=th, top=th, bottom=th); GR = PatternFill('solid', fgColor='D9D9D9')
    ws['A1'] = 'CARRELAGE TERRASSE (cuisine, toilette, bac) - QUANTITÉS GLOBALES PAR TYPE DE CARREAU'; ws['A1'].font = Font(bold=True, size=12)
    ws['A2'] = 'Quantités = surfaces nettes + 10 %. P.U du devis de base. 04/12/2026'; ws['A2'].font = Font(italic=True, size=9)
    for c, t in enumerate(('TYPE', 'CARREAU', 'U', 'Q GLOBALE', 'P.U', 'P.T', 'COMPOSITION'), 1):
        x = ws.cell(row=4, column=c, value=t); x.font = Font(bold=True); x.fill = GR; x.border = B
    r = 5
    for t, d, u, qq, pu, comp in TYPES:
        for c, v in enumerate((t, d, u, qq, pu, None, comp), 1): ws.cell(row=r, column=c, value=v).border = B
        ws.cell(row=r, column=6, value=f'=ROUND(D{r}*E{r},0)').border = B
        for c in (5, 6): ws.cell(row=r, column=c).number_format = '# ##0'
        r += 1
    ws.cell(row=r, column=2, value='TOTAL').font = Font(bold=True); ws.cell(row=r, column=6, value=f'=SUM(F5:F{r-1})').number_format = '# ##0" CFA"'
    for col, w in zip('ABCDEFG', (46, 62, 5, 12, 9, 13, 62)): ws.column_dimensions[col].width = w
    w2 = wb.create_sheet('TERRASSE REDUITE')
    w2['A1'] = 'RÉDUCTION DE LA TERRASSE (cuisine, toilette et bac retirés du carrelage de terrasse)'; w2['A1'].font = Font(bold=True, size=12)
    for c, t in enumerate(('POSTE', 'U', 'AVANT (devis de base)', 'APRÈS', 'DIFFÉRENCE'), 1):
        x = w2.cell(row=3, column=c, value=t); x.font = Font(bold=True); x.fill = GR; x.border = B
    for i, (p, u, a, b) in enumerate((('Surface de terrasse du plan (net)', 'm²', 92.53, TERR_NETTE + BAC_EMPRISE),
                                      ('Surface carrelée antidérapant (IV.3, avec +10 %)', 'm²', 101.78, q(TERR_NETTE)),
                                      ('Plinthes antidérapant terrasse (IV.4, avec +10 %)', 'ml', 61.19, q(TERR_PLINTHE))), 4):
        for c, v in enumerate((p, u, a, round(b, 2), f'=D{i}-C{i}'), 1): w2.cell(row=i, column=c, value=v).border = B
        w2.cell(row=i, column=5).number_format = '0.00'
    w2['A8'] = 'Terrasse du plan : 92.53 avant, 62.93 après (cuisine 25.50 + toilette 3.59 + murs retirés) ; le bac (2.06) est carrelé à part.'
    w2['A9'] = 'Plinthes : 34.84 de périmètre moins le mur sud de la toilette (2.85, porte et bac) et la porte de l\'ESC (0.95).'
    for col, w in zip('ABCDE', (58, 6, 22, 12, 14)): w2.column_dimensions[col].width = w
    wb.save(OUT2)
    return [(t, qq, u) for t, d, u, qq, pu, comp in TYPES]


if __name__ == '__main__':
    print(construire()); print(par_type())
