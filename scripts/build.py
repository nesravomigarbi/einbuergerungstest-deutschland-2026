#!/usr/bin/env python3
"""Build the Einbürgerungstest / Einbürgerungsstatistik dataset from official raw sources in ../_raw.
Run from the dataset folder:  python3 scripts/parse_bamf.py _raw/raw.txt _raw/questions.json && python3 scripts/build.py
Raw inputs (downloaded 2026-12-03, see README for URLs):
  _raw/bamf_katalog.pdf (-> raw.txt via pdftotext), _raw/destatis_bericht_2025.xlsx, _raw/einbtestv.html, _raw/bamf_ik_2025.pdf
No figure is estimated; derived values are labelled."""
import csv, json, re, os, hashlib, html, unicodedata
from collections import defaultdict, Counter
import openpyxl

CHECKED = '2026-12-03'
os.makedirs('data', exist_ok=True)

def write(name, rows, fields):
    with open(f'data/{name}', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        for r in rows: w.writerow({k: r.get(k, '') for k in fields})
    print(f'{name}: {len(rows)} rows')

URL_BERICHT = 'https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Migration-Integration/Publikationen/Downloads-Migration/statistischer-bericht-einbuergerungen-2010210257005.html'
URL_BERICHT_XLSX = 'https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Migration-Integration/Publikationen/Downloads-Migration/statistischer-bericht-einbuergerungen-2010210257005.xlsx?__blob=publicationFile&v=5'
URL_KATALOG = 'https://www.bamf.de/SharedDocs/Anlagen/DE/Integration/Einbuergerung/gesamtfragenkatalog-lebenindeutschland.pdf?__blob=publicationFile'
URL_KATALOG_PAGE = 'https://www.bamf.de/SharedDocs/Anlagen/DE/Integration/Einbuergerung/gesamtfragenkatalog-lebenindeutschland.html'
URL_EINBTESTV = 'https://www.gesetze-im-internet.de/einbtestv/BJNR164900008.html'
URL_IK = 'https://www.bamf.de/SharedDocs/Anlagen/DE/Statistik/Integrationskurszahlen/Bundesweit/2025-integrationskursgeschaeftsstatistik_bund.pdf?__blob=publicationFile&v=2'

# ---------------------------------------------------------------- 1. questions
q = json.load(open('_raw/questions.json', encoding='utf-8'))
def norm(s): return re.sub(r'\W+', '', unicodedata.normalize('NFC', s)).lower()
credit_re = re.compile(r'\s*(©[^|]*?|In Anlehnung an Bundeswahlordnung \(BWO\), Anlage 26)\s*$')
for x in q:
    x['bild_nachweis'] = ''
    x['bild_art'] = ''
    stem = x['frage']
    if x['enthaelt_bild'] == 'ja':
        x['bild_art'] = 'antworten'
    m = credit_re.search(stem)
    if m:
        x['bild_nachweis'] = m.group(1).strip()
        stem = stem[:m.start()].strip()
        x['bild_art'] = 'antworten' if x['frage_id'] == 'DE-ALLG-130' else 'frage'
        x['enthaelt_bild'] = 'ja'
    x['frage'] = stem
stems = defaultdict(list)
for x in q: stems[norm(x['frage'].split(' [Antworten')[0])].append(x['frage_id'])
for x in q:
    k = norm(x['frage'].split(' [Antworten')[0])
    x['frage_key'] = hashlib.sha1(k.encode()).hexdigest()[:10]
    same = [i for i in stems[k] if i != x['frage_id']]
    x['gleicher_fragetext_in'] = ' '.join(same)
    x['quelle_url'] = URL_KATALOG
    x['stand_katalog'] = '2025-05-07'
    x['abgerufen_am'] = CHECKED
qf = ['frage_id', 'teil', 'bereich', 'bundesland', 'aufgabe_nr', 'pdf_seite', 'frage', 'antwort_a', 'antwort_b', 'antwort_c', 'antwort_d',
      'anzahl_antworten', 'enthaelt_bild', 'bild_art', 'bild_nachweis', 'frage_key', 'gleicher_fragetext_in', 'stand_katalog', 'quelle_url', 'abgerufen_am']
write('einbuergerungstest_fragen_offiziell.csv', q, qf)

# catalogue overview
ov = []
groups = [('Bundesweit (Teil I)', 'bundesweit', '')] + [(l, 'bundesland', l) for l in sorted({x['bundesland'] for x in q if x['bundesland']})]
for label, bereich, land in groups:
    rows = [x for x in q if x['bereich'] == bereich and x['bundesland'] == land]
    ov.append({'bereich': bereich, 'bundesland': land, 'teil': 'I' if bereich == 'bundesweit' else 'II', 'anzahl_fragen': len(rows),
               'davon_mit_bild': sum(1 for x in rows if x['enthaelt_bild'] == 'ja'),
               'fragen_pro_fragebogen': 30 if bereich == 'bundesweit' else 3,
               'erste_frage_id': rows[0]['frage_id'], 'letzte_frage_id': rows[-1]['frage_id'],
               'quelle': 'BAMF Gesamtfragenkatalog (Stand 07.05.2025); Fragen je Fragebogen: EinbTestV § 1 Abs. 2 (33 = 30 + 3)', 'abgerufen_am': CHECKED})
ov.append({'bereich': 'gesamt', 'bundesland': '', 'teil': '', 'anzahl_fragen': len(q), 'davon_mit_bild': sum(1 for x in q if x['enthaelt_bild'] == 'ja'),
           'fragen_pro_fragebogen': 33, 'erste_frage_id': q[0]['frage_id'], 'letzte_frage_id': q[-1]['frage_id'],
           'quelle': 'BAMF Gesamtfragenkatalog (Stand 07.05.2025)', 'abgerufen_am': CHECKED})
write('einbuergerungstest_fragenkatalog_uebersicht.csv', ov, ['bereich', 'bundesland', 'teil', 'anzahl_fragen', 'davon_mit_bild', 'fragen_pro_fragebogen', 'erste_frage_id', 'letzte_frage_id', 'quelle', 'abgerufen_am'])

# ---------------------------------------------------------------- 2. facts (verified against the downloaded legal text)
t = open('_raw/einbtestv.html', encoding='utf-8', errors='replace').read()
t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
t = html.unescape(re.sub(r'<[^>]+>', '\n', t)); t = re.sub(r'\n\s*\n+', '\n', t)
def need(s):
    assert s in t, s
    return s
need('enthalten 33 Fragen, darunter jeweils drei aus den Fragen, die sich auf das Bundesland beziehen')
need('aus dem Fragenkatalog in Anlage 1 erstellten 100 Fragebögen')
need('jeweils aus vier möglichen Antworten die richtige gewählt werden muss')
need('innerhalb von 60 Minuten mindestens 17 der 33 Fragen')
need('Kostenpauschale von 25 Euro')
need('spätestens zwei Jahre nach Ausstellung der Bescheinigung zu löschen')
need('Sie gilt bei Wohnsitzwechsel fort') if 'Sie gilt bei Wohnsitzwechsel fort' in t else need('Sie gilt bei Wohnsitzwechsel auch gegenüber der dann zuständigen Behörde fort')
facts = [
 ('F01', 'Fragen je Fragebogen', '33', 'Fragen', 'EinbTestV § 1 Abs. 2', URL_EINBTESTV, ''),
 ('F02', 'davon aus den Fragen des Wohnsitz-Bundeslandes', '3', 'Fragen', 'EinbTestV § 1 Abs. 2', URL_EINBTESTV, 'Die übrigen 30 Fragen stammen aus dem bundesweiten Teil'),
 ('F03', 'Anzahl der aus dem Katalog erstellten Fragebögen', '100', 'Fragebögen', 'EinbTestV § 1 Abs. 2', URL_EINBTESTV, 'Die Fragebögen werden nicht veröffentlicht'),
 ('F04', 'Antwortmöglichkeiten je Frage, davon richtig', '4 (genau 1 richtig)', '', 'EinbTestV § 1 Abs. 1', URL_EINBTESTV, ''),
 ('F05', 'Bearbeitungszeit unter Aufsicht', '60', 'Minuten', 'EinbTestV § 1 Abs. 3', URL_EINBTESTV, ''),
 ('F06', 'Mindestzahl richtiger Antworten zum Bestehen des Einbürgerungstests', '17', 'von 33 Fragen', 'EinbTestV § 1 Abs. 3', URL_EINBTESTV, ''),
 ('F07', 'Mindestzahl richtiger Antworten für den Nachweis im Test „Leben in Deutschland“ (Integrationskurs, § 3 Abs. 1 Nr. 2 IntV)', '15', 'von 33 Fragen', 'BAMF Integrationskursgeschäftsstatistik 2025, Tabelle V-2 (Fußnote)', URL_IK, 'Für den Nachweis nach § 10 Abs. 1 S. 1 Nr. 7 StAG (Einbürgerung) sind 17 nötig'),
 ('F08', 'Kostenpauschale, die das Bundesamt pro Prüfungsteilnehmer in Rechnung stellt (Mitnutzung von BAMF-Prüfstellen durch Länder)', '25', 'EUR', 'EinbTestV § 2 Abs. 1', URL_EINBTESTV, 'Pauschale des BAMF gegenüber der Einbürgerungsbehörde bzw. dem Land; die Gebühr für Bewerber kann je nach Land/Prüfstelle abweichen'),
 ('F09', 'Aufbewahrungsfrist der erhobenen Teilnehmerdaten', '2', 'Jahre nach Ausstellung der Bescheinigung', 'EinbTestV § 4', URL_EINBTESTV, ''),
 ('F10', 'Fragen im Gesamtkatalog: bundesweit (Teil I)', str(sum(1 for x in q if x['bereich'] == 'bundesweit')), 'Fragen', 'BAMF Gesamtfragenkatalog (Stand 07.05.2025), gezählt aus der Datei; BAMF-Seite nennt 300 bundesweite Fragen', URL_KATALOG_PAGE, ''),
 ('F11', 'Fragen im Gesamtkatalog: bundeslandspezifisch (Teil II, 16 Länder × 10)', str(sum(1 for x in q if x['bereich'] == 'bundesland')), 'Fragen', 'BAMF Gesamtfragenkatalog (Stand 07.05.2025), gezählt aus der Datei; BAMF-Seite nennt 160 bundeslandspezifische Fragen', URL_KATALOG_PAGE, ''),
 ('F12', 'Fragen im Gesamtkatalog insgesamt', str(len(q)), 'Fragen', 'BAMF Gesamtfragenkatalog (Stand 07.05.2025)', URL_KATALOG, 'Antworten sind im amtlichen PDF nicht markiert und nicht Teil dieses Datensatzes'),
 ('F13', 'Stand des Gesamtfragenkatalogs', '2025-05-07', 'Datum', 'BAMF Gesamtfragenkatalog, Titelseite', URL_KATALOG, 'Das PDF weist darauf hin, dass Formulierungen leicht von den Originalfragen abweichen können'),
]
frows = [{'fakt_id': a, 'beschreibung': b, 'wert': c, 'einheit': d, 'bezug': '', 'quelle': e, 'quelle_url': f, 'hinweis': g, 'abgerufen_am': CHECKED} for a, b, c, d, e, f, g in facts]
write('einbuergerungstest_fakten.csv', frows, ['fakt_id', 'beschreibung', 'wert', 'einheit', 'bezug', 'quelle', 'quelle_url', 'hinweis', 'abgerufen_am'])

# ---------------------------------------------------------------- 3. LiD test results (BAMF)
# values transcribed from Tabelle V-1 (2009-2025) and V-2 (2021-2025); sums are validated below
V1 = [  # (jahr, gruppe, teilnehmende, bestanden)
 ('2009-2015','intern',503943,466353),('2009-2015','extern',32329,31175),('2009-2015','summe',536272,497528),
 ('2016','intern',122573,112842),('2016','extern',10136,9662),('2016','summe',132709,122504),
 ('2017','intern',211128,189670),('2017','extern',12993,12369),('2017','summe',224121,202039),
 ('2018','intern',180306,157579),('2018','extern',15681,14824),('2018','summe',195987,172403),
 ('2019','intern',150630,132544),('2019','extern',15467,14423),('2019','summe',166097,146967),
 ('2020','intern',82174,74302),('2020','extern',14516,13765),('2020','summe',96690,88067),
 ('2021','intern',74862,69376),('2021','extern',24737,23369),('2021','summe',99599,92745),
 ('2022','intern',100319,92524),('2022','extern',29041,26993),('2022','summe',129360,119517),
 ('2023','intern',271307,252755),('2023','extern',35914,33162),('2023','summe',307221,285917),
 ('2024','intern',268410,245655),('2024','extern',48057,44362),('2024','summe',316467,290017),
 ('2025','intern',254860,227069),('2025','extern',63773,58536),('2025','summe',318633,285605)]
V2 = {  # (jahr, gruppe): (15-16 Punkte, >=17 Punkte)
 ('2021','intern'):(2063,67313),('2021','extern'):(563,22806),('2021','summe'):(2626,90119),
 ('2022','intern'):(3132,89392),('2022','extern'):(836,26157),('2022','summe'):(3968,115549),
 ('2023','intern'):(8548,244207),('2023','extern'):(1032,32130),('2023','summe'):(9580,276337),
 ('2024','intern'):(9914,235741),('2024','extern'):(1494,42868),('2024','summe'):(11408,278609),
 ('2025','intern'):(10906,216163),('2025','extern'):(1972,56564),('2025','summe'):(12878,272727)}
byk = {(j, g): (n, b) for j, g, n, b in V1}
for j in {j for j, _, _, _ in V1}:
    assert byk[(j, 'intern')][0] + byk[(j, 'extern')][0] == byk[(j, 'summe')][0], j
    assert byk[(j, 'intern')][1] + byk[(j, 'extern')][1] == byk[(j, 'summe')][1], j
for (j, g), (a, b) in V2.items():
    assert a + b == byk[(j, g)][1], (j, g)
lid = []
for j, g, n, b in V1:
    r = {'jahr': j, 'gruppe': {'intern': 'intern (Teilnahmeberechtigung/-verpflichtung am Integrationskurs)', 'extern': 'extern (auf eigene Kosten, einschl. Wiederholende)', 'summe': 'Summe'}[g],
         'gruppe_code': g, 'teilnehmende': n, 'bestanden_15_oder_mehr': b, 'bestanden_prozent_15_oder_mehr_veroeffentlicht': '',
         'darunter_15_16_punkte': '', 'darunter_17_oder_mehr_punkte': '', 'anteil_17_oder_mehr_prozent_berechnet': '',
         'quelle': 'BAMF Integrationskursgeschäftsstatistik 2025, Tabelle V-1' + (' und V-2' if (j, g) in V2 else ''), 'quelle_url': URL_IK, 'abgerufen_am': CHECKED}
    if (j, g) in V2:
        r['darunter_15_16_punkte'], r['darunter_17_oder_mehr_punkte'] = V2[(j, g)]
        r['anteil_17_oder_mehr_prozent_berechnet'] = round(100 * V2[(j, g)][1] / n, 1)
    lid.append(r)
PUB = {('2009-2015','intern'):92.5,('2009-2015','extern'):96.4,('2009-2015','summe'):92.8,('2016','intern'):92.1,('2016','extern'):95.3,('2016','summe'):92.3,('2017','intern'):89.8,('2017','extern'):95.2,('2017','summe'):90.1,('2018','intern'):87.4,('2018','extern'):94.5,('2018','summe'):88.0,('2019','intern'):88.0,('2019','extern'):93.3,('2019','summe'):88.5,('2020','intern'):90.4,('2020','extern'):94.8,('2020','summe'):91.1,('2021','intern'):92.7,('2021','extern'):94.5,('2021','summe'):93.1,('2022','intern'):92.2,('2022','extern'):92.9,('2022','summe'):92.4,('2023','intern'):93.2,('2023','extern'):92.3,('2023','summe'):93.1,('2024','intern'):91.5,('2024','extern'):92.3,('2024','summe'):91.6,('2025','intern'):89.1,('2025','extern'):91.8,('2025','summe'):89.6}
for r in lid:
    r['bestanden_prozent_15_oder_mehr_veroeffentlicht'] = PUB[(r['jahr'], r['gruppe_code'])]
    calc = round(100 * r['bestanden_15_oder_mehr'] / r['teilnehmende'], 1)
    assert abs(calc - PUB[(r['jahr'], r['gruppe_code'])]) <= 0.1, (r['jahr'], r['gruppe_code'], calc)
write('lid_test_ergebnisse_2009_2025.csv', lid, ['jahr', 'gruppe', 'gruppe_code', 'teilnehmende', 'bestanden_15_oder_mehr', 'bestanden_prozent_15_oder_mehr_veroeffentlicht', 'darunter_15_16_punkte', 'darunter_17_oder_mehr_punkte', 'anteil_17_oder_mehr_prozent_berechnet', 'quelle', 'quelle_url', 'abgerufen_am'])

# ---------------------------------------------------------------- 4. Destatis tables
wb = openpyxl.load_workbook('_raw/destatis_bericht_2025.xlsx', data_only=True)
LAND = {'Baden-Wuerttemberg': 'Baden-Württemberg', 'Thueringen': 'Thüringen'}
def clean(v):
    if v is None: return ''
    if isinstance(v, float) and v.is_integer(): return str(int(v))
    return str(v).strip()
def sheet(name):
    rows = list(wb[name].iter_rows(values_only=True))
    hdr = [h for h in rows[0] if h is not None]
    k = len(hdr)
    out = []
    for r in rows[1:]:
        if all(c is None for c in r[:k]): continue
        out.append({h: clean(r[i]) for i, h in enumerate(hdr)})
    return hdr, out
def num(v):
    return '' if v in ('.', '', 'X', '-', '–') else v
def region(v):
    if v == 'Einbuergerungen_aus_dem_': return 'Einbuergerungen_aus_dem_Ausland'  # truncated cell in the source; verified = Ausland (11,515, table b01)
    return v
def bl(v):
    return LAND.get(v, v)
def key(v): return '' if v == 'Kein_Staatsangehoerigkeitsschluessel' else v
SRC = {}
def src(code, label):
    SRC[code] = label

# 4a. 12511-17 long-run series
hdr, rows = sheet('csv-12511-17')
out = []
for r in rows:
    d = r['Stichtag']
    if re.fullmatch(r'\d{2}\.\d{2}\.\d{4}', d): iso = f'{d[6:]}-{d[3:5]}-{d[:2]}'
    elif re.fullmatch(r'\d{4}', d): iso = d
    else: raise SystemExit('bad date ' + d)
    o = {'statistik_code': r['Statistik_Code'], 'statistik': r['Statistik_Label'], 'stichtag_oder_jahr': iso, 'gebiet': r['Gebiet'],
         'bevoelkerung_insgesamt_tsd': num(r['Bevoelkerung_Bevoelkerungsfortschreibung_Insgesamt_in_1000']),
         'auslaender_fortschreibung_insgesamt_tsd': num(r['Auslaender_Bevoelkerungsfortschreibung_Insgesamt_in_1000']),
         'auslaender_fortschreibung_maennlich_tsd': num(r['Auslaender_Bevoelkerungsfortschreibung_Maennlich_in_1000']),
         'auslaender_fortschreibung_weiblich_tsd': num(r['Auslaender_Bevoelkerungsfortschreibung_Weiblich_in_1000']),
         'auslaender_azr_tsd': num(r['Auslaender_AZR_in_1000']),
         'einbuergerungen_insgesamt': num(r['Einbuergerungen_Insgesamt']), 'einbuergerungen_maennlich': num(r['Einbuergerungen_Maennlich']), 'einbuergerungen_weiblich': num(r['Einbuergerungen_Weiblich']),
         'quelle_tabelle': '12511-17'}
    out.append(o)
f17 = ['statistik_code', 'statistik', 'stichtag_oder_jahr', 'gebiet', 'bevoelkerung_insgesamt_tsd', 'auslaender_fortschreibung_insgesamt_tsd', 'auslaender_fortschreibung_maennlich_tsd', 'auslaender_fortschreibung_weiblich_tsd', 'auslaender_azr_tsd', 'einbuergerungen_insgesamt', 'einbuergerungen_maennlich', 'einbuergerungen_weiblich', 'quelle_tabelle']
write('bevoelkerung_auslaender_einbuergerungen_1961_2025.csv', out, f17)
E_ser = [o for o in out if o['statistik'] == 'Einbuergerungsstatistik']
sexgap = []
for o in E_ser:
    d = int(o['einbuergerungen_insgesamt']) - int(o['einbuergerungen_maennlich']) - int(o['einbuergerungen_weiblich'])
    if d: sexgap.append((o['stichtag_oder_jahr'], o['gebiet'], d))
ser = {o['stichtag_oder_jahr']: int(o['einbuergerungen_insgesamt']) for o in E_ser if o['gebiet'] == 'Deutschland'}

# 4b. 12511-18 Länder 2021-2025
hdr, rows = sheet('csv-12511-18')
out = []
for r in rows:
    reg = region(r['Region'])
    out.append({'jahr': r['Jahr'], 'region_veroeffentlicht': reg, 'bundesland': bl(reg), 'einbuergerungen': r['Einbuergerungen_Anzahl'], 'quelle_tabelle': '12511-18'})
write('einbuergerungen_bundeslaender_2021_2025.csv', out, ['jahr', 'region_veroeffentlicht', 'bundesland', 'einbuergerungen', 'quelle_tabelle'])
land18 = defaultdict(dict)
for o in out: land18[o['jahr']][o['region_veroeffentlicht']] = int(o['einbuergerungen'])

# 4c. 12511-19 nationality 2021-2025
hdr, rows = sheet('csv-12511-19')
out = []
for r in rows:
    k = key(r['Staatsangehoerigkeitsschluessel'])
    out.append({'jahr': r['Jahr'], 'gebiet': r['Gebiet'], 'staatsangehoerigkeit': r['Staatsangehoerigkeit'], 'staatsangehoerigkeitsschluessel': k, 'ist_aggregat': 'True' if not k else 'False', 'einbuergerungen': num(r['Einbuergerungen_Anzahl']), 'quelle_tabelle': '12511-19'})
write('einbuergerungen_staatsangehoerigkeit_2021_2025.csv', out, ['jahr', 'gebiet', 'staatsangehoerigkeit', 'staatsangehoerigkeitsschluessel', 'ist_aggregat', 'einbuergerungen', 'quelle_tabelle'])
nat19 = {(o['jahr'], o['staatsangehoerigkeit']): int(o['einbuergerungen']) for o in out if o['einbuergerungen']}

# 4d. 12511-24 2025 nationality x Land x sex
hdr, rows = sheet('csv-12511-24')
out = []
for r in rows:
    k = key(r['Staatsangehoerigkeitsschluessel'])
    out.append({'jahr': r['Jahr'], 'region_veroeffentlicht': r['Region'], 'bundesland': bl(r['Region']), 'staatsangehoerigkeit': r['Staatsangehoerigkeit'], 'staatsangehoerigkeitsschluessel': k, 'ist_aggregat': 'True' if not k else 'False', 'geschlecht': r['Geschlecht'], 'einbuergerungen': num(r['Einbuergerungen_Anzahl']), 'quelle_tabelle': '12511-24'})
write('einbuergerungen_2025_bundesland_staatsangehoerigkeit_geschlecht.csv', out, ['jahr', 'region_veroeffentlicht', 'bundesland', 'staatsangehoerigkeit', 'staatsangehoerigkeitsschluessel', 'ist_aggregat', 'geschlecht', 'einbuergerungen', 'quelle_tabelle'])
t24 = out

# 4e. 12511-25 legal basis
hdr, rows = sheet('csv-12511-25')
out = []
for r in rows:
    k = key(r['Staatsangehoerigkeitsschluessel'])
    out.append({'jahr': r['Jahr'], 'gebiet': r['Gebiet'], 'staatsangehoerigkeit': r['Staatsangehoerigkeit'], 'staatsangehoerigkeitsschluessel': k, 'ist_aggregat': 'True' if not k else 'False', 'geschlecht': r['Geschlecht'], 'rechtsgrund': r['Rechtsgrund'], 'einbuergerungen': num(r['Einbuergerungen_Anzahl']), 'quelle_tabelle': '12511-25'})
write('einbuergerungen_2025_rechtsgrund.csv', out, ['jahr', 'gebiet', 'staatsangehoerigkeit', 'staatsangehoerigkeitsschluessel', 'ist_aggregat', 'geschlecht', 'rechtsgrund', 'einbuergerungen', 'quelle_tabelle'])
t25 = out

# 4f. 12511-23 residence duration
hdr, rows = sheet('csv-12511-23')
out = []
for r in rows:
    k = key(r['Staatsangehoerigkeitsschluessel'])
    out.append({'jahr': r['Jahr'], 'gebiet': r['Gebiet'], 'staatsangehoerigkeit': r['Staatsangehoerigkeit'], 'staatsangehoerigkeitsschluessel': k, 'ist_aggregat': 'True' if not k else 'False', 'aufenthaltsdauer': r['Aufenthaltsdauer'], 'einbuergerungen': num(r['Einbuergerungen_Anzahl']), 'quelle_tabelle': '12511-23'})
write('einbuergerungen_2025_aufenthaltsdauer.csv', out, ['jahr', 'gebiet', 'staatsangehoerigkeit', 'staatsangehoerigkeitsschluessel', 'ist_aggregat', 'aufenthaltsdauer', 'einbuergerungen', 'quelle_tabelle'])
t23 = out

# 4g. 12511-21 age x sex
hdr, rows = sheet('csv-12511-21')
out = [{'jahr': r['Jahr'], 'gebiet': r['Gebiet'], 'alter_in_jahren': r['Alter_in_Jahren'], 'geschlecht': r['Geschlecht'], 'einbuergerungen': num(r['Einbuergerungen_Anzahl']), 'quelle_tabelle': '12511-21'} for r in rows]
write('einbuergerungen_2025_alter_geschlecht.csv', out, ['jahr', 'gebiet', 'alter_in_jahren', 'geschlecht', 'einbuergerungen', 'quelle_tabelle'])
t21 = out

# 4h. applications / procedures / naturalisations by Land (b01) and procedure outcome (15)
hdr, rows = sheet('csv-12511-b01')
out = [{'statistik': r['Statistik_Label'], 'jahr': r['Jahr'], 'region_veroeffentlicht': r['Region'], 'bundesland': bl(r['Region']), 'geschlecht': r['Geschlecht'], 'anzahl': r['Anzahl'], 'quelle_tabelle': '12511-b01'} for r in rows]
write('antraege_verfahren_einbuergerungen_2025_laender.csv', out, ['statistik', 'jahr', 'region_veroeffentlicht', 'bundesland', 'geschlecht', 'anzahl', 'quelle_tabelle'])
b01 = out
hdr, rows = sheet('csv-12511-15')
out = [{'jahr': r['Jahr'], 'region_veroeffentlicht': r['Region'], 'bundesland': bl(r['Region']), 'geschlecht': r['Geschlecht'], 'verfahrenserledigungsart': r['Verfahrenserledigungsart'], 'anzahl': num(r['Verfahrenserledigungen_Anzahl']), 'quelle_tabelle': '12511-15'} for r in rows]
write('verfahrenserledigungen_2025_laender_art.csv', out, ['jahr', 'region_veroeffentlicht', 'bundesland', 'geschlecht', 'verfahrenserledigungsart', 'anzahl', 'quelle_tabelle'])
t15 = out

# ---------------------------------------------------------------- 5. consistency checks (reported, never "fixed": figures stay as published)
LAENDER16 = ['Baden-Wuerttemberg','Bayern','Berlin','Brandenburg','Bremen','Hamburg','Hessen','Mecklenburg-Vorpommern','Niedersachsen','Nordrhein-Westfalen','Rheinland-Pfalz','Saarland','Sachsen','Sachsen-Anhalt','Schleswig-Holstein','Thueringen']
report = []
def chk(label, a, b):
    status = 'OK' if a == b else f'DIFF {a - b:+d}'
    report.append(f'[{status}] {label}: {a} vs {b}')
    return a == b
report.append('12511-17: Differenz Insgesamt minus (männlich + weiblich), wie veröffentlicht: ' + (str(sexgap) if sexgap else 'keine'))
for y in ['2021','2022','2023','2024','2025']:
    s16 = sum(land18[y][l] for l in LAENDER16); aus = land18[y]['Einbuergerungen_aus_dem_Ausland']; de = land18[y]['Deutschland']
    chk(f'{y} Tabelle 12511-18: Summe 16 Länder + Ausland vs Deutschland', s16 + aus, de)
    chk(f'{y} 12511-19 Insgesamt vs 12511-18 Deutschland', nat19[(y, 'Insgesamt')], de)
    chk(f'{y} 12511-17 Zeitreihe vs 12511-18 Deutschland', ser[y], de)
tot = {(o['region_veroeffentlicht'], o['geschlecht']): int(o['einbuergerungen']) for o in t24 if o['staatsangehoerigkeit'] == 'Insgesamt' and o['einbuergerungen']}
for l in LAENDER16:
    chk(f'2025 12511-24 {l} Insgesamt vs 12511-18', tot[(l, 'Insgesamt')], land18['2025'][l])
    chk(f'2025 12511-24 {l} männlich+weiblich vs Insgesamt', tot[(l, 'Maennlich')] + tot[(l, 'Weiblich')], tot[(l, 'Insgesamt')])
chk('2025 12511-24 Deutschland Insgesamt', tot[('Deutschland', 'Insgesamt')], 333343)
chk('2025 12511-24 Summe 16 Länder vs Deutschland (Tabelle enthält kein Ausland)', sum(tot[(l, 'Insgesamt')] for l in LAENDER16), tot[('Deutschland', 'Insgesamt')])
ages = sum(int(o['einbuergerungen']) for o in t21 if o['geschlecht'] == 'Insgesamt' and o['einbuergerungen'])
chk('2025 12511-21 Summe aller Altersjahre vs 333343', ages, 333343)
dur = {o['aufenthaltsdauer']: int(o['einbuergerungen']) for o in t23 if o['staatsangehoerigkeit'] == 'Insgesamt' and o['einbuergerungen']}
chk('2025 12511-23 Summe der Aufenthaltsdauer-Klassen vs Insgesamt', sum(v for k, v in dur.items() if k != 'Aufenthaltsdauer_Insgesamt'), dur['Aufenthaltsdauer_Insgesamt'])
chk('2025 12511-23 Aufenthaltsdauer Insgesamt vs 333343', dur['Aufenthaltsdauer_Insgesamt'], 333343)
rg = {(o['geschlecht'], o['rechtsgrund']): int(o['einbuergerungen']) for o in t25 if o['staatsangehoerigkeit'] == 'Insgesamt' and o['einbuergerungen']}
chk('2025 12511-25 Rechtsgrund Insgesamt vs 333343', rg[('Insgesamt', 'Insgesamt')], 333343)
bb = {(o['statistik'], o['region_veroeffentlicht'], o['geschlecht']): int(o['anzahl']) for o in b01}
for st in ['Einbuergerungsantragsstatistik', 'Verfahrenserledigungsstatistik', 'Einbuergerungsstatistik']:
    chk(f'2025 12511-b01 {st}: Summe Länder+Ausland vs Deutschland', sum(bb[(st, l, 'Insgesamt')] for l in LAENDER16 + ['Ausland']), bb[(st, 'Deutschland', 'Insgesamt')])
t15d = {(o['region_veroeffentlicht'], o['geschlecht'], o['verfahrenserledigungsart']): int(o['anzahl']) for o in t15 if o['anzahl']}
parts = sum(t15d[('Deutschland', 'Insgesamt', a)] for a in ['Einbuergerung_(Erstentscheidung)', 'Ablehnung', 'Ruecknahme_des_Antrags', 'Sonstiges'])
chk('2025 12511-15 Deutschland: Arten summiert vs Insgesamt', parts, t15d[('Deutschland', 'Insgesamt', 'Insgesamt')])
chk('2025 12511-15 Deutschland Insgesamt vs b01 Verfahrenserledigungen', t15d[('Deutschland', 'Insgesamt', 'Insgesamt')], bb[('Verfahrenserledigungsstatistik', 'Deutschland', 'Insgesamt')])
open('_raw/consistency_report.txt', 'w').write('\n'.join(report) + '\n')
print('\n'.join(report))

# ---------------------------------------------------------------- 6. sources table
srcs = [
 ('BAMF-KATALOG', 'BAMF, Gesamtfragenkatalog zum Test „Leben in Deutschland“ und zum „Einbürgerungstest“, Stand 07.05.2025 (PDF, 191 Seiten)', URL_KATALOG, 'Amtliches Werk: Anlage 1 zur EinbTestV (§ 5 Abs. 1 UrhG, gemeinfrei) – das BAMF-PDF kann in Wortlaut-Details vom konsolidierten Verordnungstext abweichen (siehe README)'),
 ('EINBTESTV', 'Einbürgerungstestverordnung (EinbTestV), Stand: zuletzt geändert durch Art. 1 V v. 21.6.2024 I Nr. 211', URL_EINBTESTV, 'Amtliches Werk (§ 5 Abs. 1 UrhG, gemeinfrei)'),
 ('DESTATIS-BERICHT', 'Statistisches Bundesamt (Destatis), Statistischer Bericht – Einbürgerungsstatistiken 2025 (EVAS 12511), erschienen 3.6.2026, Tabelle 12511-15 korrigiert 23.11.2026; Artikelnummer 2010210257005', URL_BERICHT, 'Impressum: „Vervielfältigung und Verbreitung, auch auszugsweise, mit Quellenangabe gestattet“; GENESIS-Daten: Datenlizenz Deutschland – Namensnennung – Version 2.0 (dl-de/by-2-0)'),
 ('DESTATIS-XLSX', 'Statistischer Bericht 2025, Excel-Datei mit Tabellen 12511-01 bis 12511-26 und CSV-Tabellen', URL_BERICHT_XLSX, 'wie DESTATIS-BERICHT'),
 ('DESTATIS-COPYRIGHT', 'Destatis, Copyright für Datenbank GENESIS-Online (Datenlizenz Deutschland – Namensnennung 2.0)', 'https://www.destatis.de/DE/Service/Impressum/copyright-genesis-online.html', 'dl-de/by-2-0, Lizenztext: https://www.govdata.de/dl-de/by-2-0'),
 ('BAMF-IKGS-2025', 'BAMF, Bericht zur Integrationskursgeschäftsstatistik für das Jahr 2025 (Abfragestand 1. April 2026), Tabellen V-1 und V-2', URL_IK, 'Zahlen/Fakten mit Quellenangabe; das BAMF-Dokument selbst enthält keine Lizenzangabe (BAMF-Seiten sind allgemein urheberrechtlich geschützt: Zahlen werden zitiert, nicht der Berichtstext)'),
]
write('quellen.csv', [{'quell_id': a, 'titel': b, 'url': c, 'lizenz_hinweis': d, 'abgerufen_am': CHECKED} for a, b, c, d in srcs], ['quell_id', 'titel', 'url', 'lizenz_hinweis', 'abgerufen_am'])
