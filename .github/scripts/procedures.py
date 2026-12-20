# Procédures d'urbanisme par commune (Docurba, API publique /api/communes) → data/procedures/<département>.json
# Garde, pour chaque commune : l'état du plan, le document opposable et, s'il existe, le plan en cours (élaboration, révision).
import csv, io, json, os, time, urllib.request, datetime
DEPS = [f'{i:02d}' for i in range(1, 20)] + ['2A', '2B'] + [f'{i:02d}' for i in range(21, 96)] + ['971', '972', '973', '974', '976']
OUT = 'data/procedures'
os.makedirs(OUT, exist_ok=True)
def get(dep):
    url = 'https://docurba.beta.gouv.fr/api/communes?departement=' + dep
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'ARPENT (yugz8.github.io) procedures d urbanisme'})
            with urllib.request.urlopen(req, timeout=120) as r: return r.read().decode('utf-8-sig')
        except Exception as e:
            print(dep, 'essai', k + 1, e); time.sleep(5 * (k + 1))
    return None
pick = lambda row, *ks: {k.split('_', 1)[1]: row[k] for k in ks if row.get(k)}
today = datetime.date.today().isoformat(); ok = 0; enc = 0
for dep in DEPS:
    txt = get(dep)
    if txt is None: continue
    communes = {}
    for row in csv.DictReader(io.StringIO(txt)):
        insee = row.get('code_insee')
        if not insee: continue
        c = {'nom': row.get('com_nom', ''), 'etat': row.get('plan_libelle_code_etat_simplifie', '') or row.get('plan_libelle_code_etat_complet', '')}
        pa = pick(row, 'pa_type_document', 'pa_type_procedure', 'pa_date_approbation', 'pa_date_executoire')
        if pa: c['opposable'] = pa
        if row.get('pc_docurba_id'):
            c['en_cours'] = pick(row, 'pc_type_document', 'pc_type_procedure', 'pc_date_prescription', 'pc_date_arret_projet', 'pc_date_pac', 'pc_objets', 'pc_nb_communes', 'pc_sectoriel')
            enc += 1
        if row.get('cp_nom'): c['porteur'] = row['cp_nom']
        communes[insee] = c
    if not communes: continue
    json.dump({'source': 'Docurba (docurba.beta.gouv.fr, API publique /api/communes) : procédures principales (élaboration, révision)', 'maj': today, 'departement': dep, 'communes': communes},
              open(f'{OUT}/{dep}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    ok += 1
json.dump({'maj': today, 'departements': ok, 'communes_avec_procedure_en_cours': enc}, open(f'{OUT}/index.json', 'w'), ensure_ascii=False)
print(ok, 'départements,', enc, 'communes avec une procédure en cours')
if ok < 80: raise SystemExit('trop peu de départements lus : ' + str(ok))
