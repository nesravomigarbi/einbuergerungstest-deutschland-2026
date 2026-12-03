#!/usr/bin/env python3
"""Parse the BAMF Gesamtfragenkatalog (Stand 07.05.2025) text into a tidy CSV.
Input: pdftotext (non-layout) output of the official PDF. No values are invented; answers are NOT in the source."""
import re, csv, sys, json
src, out = sys.argv[1], sys.argv[2]
txt = open(src, encoding='utf-8').read()
BUL = '\uf0a3'
lines = []
for pg, ptxt in enumerate(txt.split('\f'), start=1):
    for l in ptxt.split('\n'):
        lines.append((pg, l))
cur_part, cur_land = None, None
blocks = []  # (part, land, nr, [lines])
cur = None
i = 0
for pgno, ln in lines:
    s = ln.strip()
    if re.fullmatch(r'Seite \d+ von 191', s):
        continue
    if s == 'Teil I':
        cur_part, cur_land = 'general', ''; cur = None; continue
    if s == 'Teil II':
        cur_part = 'land'; cur = None; continue
    m = re.fullmatch(r'Fragen für das Bundesland (.+)', s)
    if m:
        cur_land = m.group(1); continue
    if s == 'Allgemeine Fragen' and cur is None:
        continue
    m = re.fullmatch(r'Aufgabe (\d+)', s)
    if m:
        cur = (cur_part, cur_land, int(m.group(1)), [], pgno)
        blocks.append(cur); continue
    if cur is not None:
        cur[3].append(ln)

def join(ls):
    return re.sub(r'\s+', ' ', ' '.join(x.strip() for x in ls if x.strip())).strip()

rows = []
for part, land, nr, ls, pgno in blocks:
    # split on bullet. Two glyph styles exist in the PDF: U+F0A3 (bullet before option text) and
    # U+25A1 (2025 additions; bare boxes may precede the option lines).
    stem, opts, curopt, pending = [], [], None, 0
    for ln in ls:
        s = ln.strip()
        if s.startswith(BUL):
            rest = s[1:].strip()
            curopt = [rest] if rest else []
            opts.append(curopt); continue
        if s.startswith('\u25a1'):
            rest = s[1:].strip()
            if rest:
                curopt = [rest]; opts.append(curopt)
            else:
                pending += 1
                if curopt is None: curopt = []; opts.append(curopt)  # mark stem finished (placeholder, dropped below)
            continue
        if not s:
            continue
        if curopt is None:
            stem.append(ln)
        elif pending > 0:
            curopt = [s]; opts.append(curopt); pending -= 1
        else:
            curopt.append(ln)
    o = [join(x) for x in opts]
    o = [x for x in o if x or part == 'xx']
    st = join(stem)
    rows.append((part, land, nr, st, o, pgno))

gen = [r for r in rows if r[0] == 'general']; lnd = [r for r in rows if r[0] == 'land']
print('general', len(gen), 'land', len(lnd), file=sys.stderr)
res = []
for part, land, nr, st, o, pgno in rows:
    if part == 'general':
        qid = f'DE-ALLG-{nr:03d}'; scope = 'bundesweit'
    else:
        qid = f'DE-{land}-{nr:02d}'; scope = 'bundesland'
    img = any(re.fullmatch(r'Bild \d+', x) for x in o) or bool(re.search(r'\bBild \d\b', st))
    st = re.sub(r'^\d+\.\s+', '', st)
    if img:
        st = re.sub(r'(\s*Bild \d)+\s*$', '', st).strip()
        o = [f'Bild {k+1}' for k in range(len(o))]
        st = st + ' [Antworten sind Abbildungen: Bild 1-4]'
    res.append({'frage_id': qid, 'teil': 'I' if part == 'general' else 'II', 'bereich': scope,
                'bundesland': land, 'aufgabe_nr': nr, 'frage': st,
                'antwort_a': o[0] if len(o) > 0 else '', 'antwort_b': o[1] if len(o) > 1 else '',
                'antwort_c': o[2] if len(o) > 2 else '', 'antwort_d': o[3] if len(o) > 3 else '',
                'anzahl_antworten': len(o), 'pdf_seite': pgno, 'enthaelt_bild': 'ja' if img else 'nein'})
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
