"""Edicule (cage d'escalier de la terrasse) : enduit murs int/ext + dalle N6 12+4 -> ciment, sable, gravier.
Sources : plan EDICULE (5.58 x 2.50 ext, 5.28 x 2.20 int), niveaux terrasse 10.65 / edicule 14.05, coffrage N6 12+4, X1/X3 15x40, X2/X4 15x30.
Base atelier : enduit mur 0.0077 t + 0.0242 m3 /m2 ; plafond 0.0063 t + 0.0198 m3 /m2 ; béton 350 : 0.35 t + 0.40 m3 + 0.80 m3 /m3 ; 12+4 = 0.064 m3/m2 ; perte 10 %.
python3 -I projet/metre/edicule_quantites.py"""
import json, os
H_EXT = 14.05 - 10.65                 # sol terrasse -> dessus dalle
H_INT = H_EXT - 0.16                  # moins la dalle 12+4
PORTE = 0.90 * 2.20                   # hypothèse : une porte (arc dessiné au plan), déduite sur chaque face
P_INT, P_EXT = 2 * (5.28 + 2.20), 2 * (5.58 + 2.50)
S_INT = round(P_INT * H_INT - PORTE, 2); S_EXT = round(P_EXT * H_EXT - PORTE, 2); S_PLAF = round(5.28 * 2.20, 2)
enduit_t = S_INT * 0.0077 + S_EXT * 0.0077; enduit_s = (S_INT + S_EXT) * 0.0242
plaf_t, plaf_s = S_PLAF * 0.0063, S_PLAF * 0.0198
v_dalle = S_PLAF * 0.064 * 1.10
v_pout = (2 * 0.15 * 0.40 * 5.28 + 2 * 0.15 * 0.30 * 2.20) * 1.10
def beton(v): return {'m3': round(v, 2), 'ciment_t': round(v * .35, 2), 'sacs_50kg': -int(-v * .35 / .05 // 1), 'sable_m3': round(v * .40, 2), 'gravier_m3': round(v * .80, 2)}
out = {'enduit_murs': {'int_m2': S_INT, 'ext_m2': S_EXT, 'total_m2': round(S_INT + S_EXT, 2), 'ciment_t': round(enduit_t, 2), 'sacs_50kg': -int(-enduit_t / .05 // 1), 'sable_m3': round(enduit_s, 2)},
       'enduit_plafond': {'m2': S_PLAF, 'ciment_t': round(plaf_t, 3), 'sable_m3': round(plaf_s, 2)},
       'dalle_N6': beton(v_dalle), 'poutres_X1_X4': beton(v_pout), 'dalle_et_poutres': beton(v_dalle + v_pout)}
assert abs(S_PLAF - 11.62) < 0.01 and 99 < S_INT + S_EXT < 100
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edicule_quantites.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
