"""Mbao : enduit extérieur des mitoyennetés (traits rouges du client 28/12), édicule (enduit + dalle), 3 dallages RDC -> ciment, sable, gravier et montants.
Entrées client : enduit mitoyen de +3.85 (plancher R+1) à +10.65 (terrasse) + acrotère 1.20 = 8.00 m ; dallages e = 0.10 : cour arrière (JARDIN 9.69), cour avant (COURS 9.18),
trottoir 2.00 x 8.57. Ciment 72 000 F/t (client) ; sable 7 000 F/m3 et gravier 27 500 F/m3 (base de prix de l'atelier, Sénégal). Taux de l'atelier : enduit mur 0.0077 t + 0.0242 m3 /m2 ;
béton dosé à 350 : 0.35 t + 0.40 m3 + 0.80 m3 /m3 ; perte 10 %.   python3 -I projet/metre/mitoyennete_dallage_edicule.py
Longueurs relevées sur le plan terrasse (vectoriel, 51.5 pt/m) : mur ouest 15.17 ; mur est du toit de la toilette au sud 11.61 ; décroché : mur est cuisine 3.57 + mur nord toilette 2.99."""
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), 'livrables', 'MBAO_Mitoyennete_edicule_dallages_quantites.xlsx')
P_CIM, P_SAB, P_GRA = 72000, 7000, 27500
H = 8.00; PERTE = 1.10; E = json.load(open(os.path.join(HERE, 'edicule_quantites.json')))
rows = [  # (ouvrage, quantité, unité, type)  type : 'e' enduit mur (m2) ou 'b' béton (m3)
    ('Enduit extérieur mitoyen - mur ouest + mur est (15.17 + 11.61) x 8.00', round((15.17 + 11.61) * H, 2), 'm2', 'e'),
    ('Enduit extérieur - décroché cuisine/toilette (3.57 + 2.99) x 8.00 - fenêtres 3.10 (à confirmer)', round((3.57 + 2.99) * H - 3.10, 2), 'm2', 'e'),
    ('Edicule - enduit intérieur', E['enduit_murs']['int_m2'], 'm2', 'e'),
    ('Edicule - enduit extérieur', E['enduit_murs']['ext_m2'], 'm2', 'e'),
    ('Edicule - dalle 12+4 (11.62 m2, perte 10 %)', E['dalle_N6']['m3'], 'm3', 'b'),
    ('Dallage cour arrière (JARDIN 9.69 m2, e 0.10, perte 10 %)', round(9.69 * .10 * PERTE, 3), 'm3', 'b'),
    ('Dallage cour avant (COURS 9.18 m2, e 0.10, perte 10 %)', round(9.18 * .10 * PERTE, 3), 'm3', 'b'),
    ('Toilette RDC (façade, 2.00 x 1.78 = 3.55 m2) - dallage e 0.10, perte 10 %', round(3.55 * .10 * PERTE, 3), 'm3', 'b'),
    ('Toilette RDC - enduit intérieur 7.56 m x 3.24 - porte 1.98 - fenêtre 0.60 (à confirmer)', round(7.56 * 3.24 - 1.98 - 0.60, 2), 'm2', 'e'),
    ('Dallage trottoir (2.00 x 8.57 = 17.14 m2, e 0.10, perte 10 %)', round(17.14 * .10 * PERTE, 3), 'm3', 'b')]
wb = Workbook(); ws = wb.active; ws.title = 'Quantites'
ws.append(['Prix', 'Ciment F/t', P_CIM, 'Sable F/m3', P_SAB, 'Gravier F/m3', P_GRA]); ws.append([])
ws.append(['Ouvrage', 'Quantité', 'Unité', 'Ciment (t)', 'Sable (m3)', 'Gravier (m3)', 'Montant ciment', 'Montant sable', 'Montant gravier', 'Total F CFA'])
for c in ws[3]: c.font = Font(bold=True)
for i, (nom, q, u, t) in enumerate(rows):
    r = 4 + i
    k = (0.0077, 0.0242, 0) if t == 'e' else (0.35, 0.40, 0.80)
    ws.append([nom, q, u, f'=B{r}*{k[0]}', f'=B{r}*{k[1]}', f'=B{r}*{k[2]}', f'=D{r}*$C$1', f'=E{r}*$E$1', f'=F{r}*$G$1', f'=SUM(G{r}:I{r})'])
n = 3 + len(rows)
ws.append(['TOTAL', '', '', f'=SUM(D4:D{n})', f'=SUM(E4:E{n})', f'=SUM(F4:F{n})', f'=SUM(G4:G{n})', f'=SUM(H4:H{n})', f'=SUM(I4:I{n})', f'=SUM(J4:J{n})'])
for c in ws[n + 1]: c.font = Font(bold=True)
ws.append([]); ws.append(['Pour mémoire (non compté) : poutres X1-X4 de l\'édicule, 0.91 m3 : ciment 0.32 t, sable 0.37 m3, gravier 0.73 m3 ; poteaux, hérisson et lit de sable sous dallage.'])
ws.column_dimensions['A'].width = 78
for col in 'BCDEFGHIJ': ws.column_dimensions[col].width = 14
os.makedirs(os.path.dirname(OUT), exist_ok=True); wb.save(OUT)
tot = {'ciment': 0, 'sable': 0, 'gravier': 0}
for nom, q, u, t in rows:
    k = (0.0077, 0.0242, 0) if t == 'e' else (0.35, 0.40, 0.80); c, s, g = q * k[0], q * k[1], q * k[2]
    tot['ciment'] += c; tot['sable'] += s; tot['gravier'] += g
    print('%-98s %8.2f %s  C %.2f t  S %.2f  G %.2f  = %7.0f F' % (nom, q, u, c, s, g, c * P_CIM + s * P_SAB + g * P_GRA))
print('TOTAL ciment %.2f t (%d sacs) = %d F ; sable %.2f m3 = %d F ; gravier %.2f m3 = %d F ; general %d F' % (tot['ciment'], -int(-tot['ciment'] / .05 // 1), tot['ciment'] * P_CIM, tot['sable'], tot['sable'] * P_SAB, tot['gravier'], tot['gravier'] * P_GRA, tot['ciment'] * P_CIM + tot['sable'] * P_SAB + tot['gravier'] * P_GRA))
