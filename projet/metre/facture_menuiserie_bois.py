"""Facture MENUISERIE BOIS (projet MBAO) : quantités du DQE second oeuvre (OFFRE 03, lot F), prix unitaire unique 165 000 F CFA par porte.
python3 -I projet/metre/facture_menuiserie_bois.py  ->  projet/livrables/FACTURE_MENUISERIE_BOIS_165000.pdf
Présentation de la facture type « Travaux supplémentaires cuisine » (facture 20261001)."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'livrables', 'FACTURE_MENUISERIE_BOIS_165000.pdf')
PU = 165000
DESIG = 'F/P de portes pleines sur batie dormant y/c suggestion dim.83x220 à 1 vantail'
# quantités du DQE (lot F, pages 7-8) : RDC 1+2, étage 01 3+3, étage 02 3+2 = 14 portes
SECTIONS = [('I', 'MENUISERIES BOIS RDC', [('I.1', 1), ('I.2', 2)]),
            ('II', 'MENUISERIES BOIS ETAGE 01', [('II.1', 3), ('II.2', 3)]),
            ('III', 'MENUISERIES BOIS ETAGE 02', [('III.1', 3), ('III.2', 2)])]
AVANCE = 1500000
NUM = '20261201'; DATE = '03/12/2026'


def f(n): return '{:,.0f}'.format(n).replace(',', ' ')


def lettres(n):
    u = ['', 'un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix', 'onze', 'douze', 'treize', 'quatorze', 'quinze', 'seize', 'dix-sept', 'dix-huit', 'dix-neuf']
    d = ['', '', 'vingt', 'trente', 'quarante', 'cinquante', 'soixante']
    def c99(x):
        if x < 20: return u[x]
        if x < 70: return d[x // 10] + (' et un' if x % 10 == 1 else ('-' + u[x % 10] if x % 10 else ''))
        if x < 80: return 'soixante' + (' et onze' if x == 71 else '-' + u[x - 60])
        return 'quatre-vingt' + ('s' if x == 80 else '-' + (u[x - 80]))
    def c999(x):
        h, r = divmod(x, 100); s = ''
        if h: s = ('cent' if h == 1 else u[h] + ' cent') + ('s' if h > 1 and not r else '')
        return (s + ' ' + c99(r)).strip() if r else s
    m, r = divmod(n, 1000000); k, r = divmod(r, 1000); out = []
    if m: out.append(c999(m) + (' million' if m == 1 else ' millions'))
    if k: out.append(('mille' if k == 1 else c999(k) + ' mille'))
    if r: out.append(c999(r))
    return ' '.join(out)


def construire():
    st = lambda **k: ParagraphStyle('s', fontName=k.pop('fn', 'Helvetica'), fontSize=k.pop('fs', 9), leading=k.pop('ld', 11), **k)
    T = lambda t, **k: Paragraph(t, st(fn='Times-Roman', fs=9, ld=10.5, **k))
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=14 * mm, bottomMargin=14 * mm, title='Facture menuiserie bois - MBAO', author='D&F ENGINEERING')
    el = [Paragraph('<b>PROJET DE CONSTRUCTION D’UN BATIMENT RDC +2 ETAGE A USAGE D’HABITATION SUR LE LOT N177 DU TF 9957/DP<br/>TRAVAUX DE MENUISERIE BOIS</b>', st(fs=10.5, ld=13)),
          Spacer(1, 6), Paragraph('<b>Client</b>: Mr Mouhamed BADIANE<br/><b>ENTREPRENEUR :</b> Moussa DIARRASSOUBA<br/>le %s' % DATE, st(fs=10.5, ld=13)), Spacer(1, 10)]
    t = Table([['FACTURE N°%s' % NUM]], colWidths=[182 * mm]); t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.Color(.85, .85, .85)), ('BOX', (0, 0), (-1, -1), 1.2, colors.black), ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('FONT', (0, 0), (-1, -1), 'Helvetica-Bold', 12)]))
    el += [t, Spacer(1, 8)]
    rows = [['N°', 'DESIGNATION DES OUVRAGES', 'U', 'Q', 'P.U', 'P.T']]; sty = [('FONT', (0, 0), (-1, 0), 'Times-Bold', 10), ('BACKGROUND', (0, 0), (-1, 0), colors.Color(.85, .85, .85)), ('ALIGN', (0, 0), (-1, 0), 'CENTER')]
    recap = []; total = 0; nb = 0
    for no, titre, items in SECTIONS:
        rows.append([no, titre, '', '', '', '']); r0 = len(rows) - 1
        sty += [('BACKGROUND', (0, r0), (-1, r0), colors.Color(.85, .85, .85)), ('FONT', (0, r0), (-1, r0), 'Helvetica-Bold', 9), ('SPAN', (1, r0), (-1, r0))]
        sous = 0
        for n_, q in items:
            pt = q * PU; sous += pt; nb += q
            rows.append([n_, T(DESIG), 'U', '%d,00' % q, f(PU), f(pt)])
        rows.append(['SOUS TOTAL ' + titre.title().replace('Menuiseries Bois', 'Menuiseries Bois'), '', '', '', '', f(sous) + ' CFA']); r1 = len(rows) - 1
        sty += [('SPAN', (0, r1), (4, r1)), ('FONT', (0, r1), (-1, r1), 'Helvetica-Bold', 10), ('ALIGN', (0, r1), (4, r1), 'CENTER'), ('ALIGN', (5, r1), (5, r1), 'RIGHT'), ('LINEABOVE', (0, r1), (-1, r1), 1.2, colors.black)]
        recap.append((no, titre, sous)); total += sous
    sty += [('GRID', (0, 0), (-1, -1), 0.5, colors.black), ('BOX', (0, 0), (-1, -1), 1.2, colors.black), ('FONT', (0, 1), (-1, -1), 'Times-Roman', 9), ('ALIGN', (2, 1), (5, -1), 'RIGHT'), ('ALIGN', (2, 1), (2, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]
    # les lignes de titre et de sous-total gardent leurs polices
    for no, titre, items in SECTIONS: pass
    tb = Table(rows, colWidths=[12 * mm, 90 * mm, 10 * mm, 16 * mm, 24 * mm, 30 * mm], repeatRows=1); tb.setStyle(TableStyle(sty))
    el += [tb, Spacer(1, 12)]
    r2 = [['PROJET COMPLET', ''], ['N°', 'DESIGNATION', 'MONTANT EN HT/HD']]
    rr = [['PROJET COMPLET', '', ''], ['N°', 'DESIGNATION', 'MONTANT EN HT/HD']] + [[a, b, f(c) + ' F CFA'] for a, b, c in recap] + [['TOTAL GENERAL HT/HD', '', f(total) + ' F CFA']]
    tr = Table(rr, colWidths=[16 * mm, 106 * mm, 60 * mm])
    tr.setStyle(TableStyle([('SPAN', (0, 0), (-1, 0)), ('SPAN', (0, -1), (1, -1)), ('BACKGROUND', (0, 0), (-1, 0), colors.Color(.85, .85, .85)), ('BACKGROUND', (0, -1), (-1, -1), colors.Color(.85, .85, .85)), ('FONT', (0, 0), (-1, 1), 'Times-Bold', 10), ('FONT', (0, 2), (-1, -2), 'Times-Roman', 10), ('FONT', (0, -1), (-1, -1), 'Times-Bold', 10), ('FONT', (2, 2), (2, -2), 'Times-Bold', 10),
                            ('ALIGN', (0, 0), (-1, 1), 'CENTER'), ('ALIGN', (0, -1), (1, -1), 'CENTER'), ('ALIGN', (2, 2), (2, -1), 'RIGHT'), ('GRID', (0, 0), (-1, -1), 0.5, colors.black), ('BOX', (0, 0), (-1, -1), 1.2, colors.black)]))
    av = Table([['AVANCE DE DEMARRAGE (achat, fabrication et pose des cadres)', f(AVANCE) + ' F CFA'], ['RESTE A PAYER APRES AVANCE', f(total - AVANCE) + ' F CFA']], colWidths=[122 * mm, 60 * mm])
    av.setStyle(TableStyle([('FONT', (0, 0), (-1, -1), 'Times-Bold', 10), ('ALIGN', (1, 0), (1, -1), 'RIGHT'), ('GRID', (0, 0), (-1, -1), 0.5, colors.black), ('BOX', (0, 0), (-1, -1), 1.2, colors.black), ('BACKGROUND', (0, 0), (-1, 0), colors.Color(.93, .93, .93))]))
    el += [tr, Spacer(1, 8), av, Spacer(1, 18), Paragraph('<font color="#888888">Arrêté cette présente facture à la somme de</font>', st(fs=11, ld=14, alignment=1)),
           Paragraph('<b>%s francs CFA</b>' % (lettres(total)[0].upper() + lettres(total)[1:]), st(fs=11.5, ld=14, alignment=1)), Spacer(1, 16),
           Paragraph('<b><u>MOUSSA DIARRASSOUBA</u></b><br/>Cachet et signature :', st(fs=9, ld=11, alignment=2)), Spacer(1, 60)]
    doc.build(el)
    return nb, total


if __name__ == '__main__':
    nb, total = construire(); print('%d portes x %s = %s CFA' % (nb, f(PU), f(total))); print(lettres(total))
