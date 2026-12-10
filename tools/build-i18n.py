#!/usr/bin/env python3
"""Genera le versioni lingua (en/, fr/, de/, gsw/) a partire da index.html (italiano).
Uso: python3 tools/build-i18n.py   (dalla cartella del sito)
Traduzioni in tools/i18n/<lingua>.json, chiavi = id di tools/i18n/strings.json."""
import re, json, html, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I = os.path.join(ROOT, 'tools', 'i18n')
src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
strings = json.load(open(f'{I}/strings.json', encoding='utf-8'))
ids = json.load(open(f'{I}/ids.json', encoding='utf-8'))
by_it = {x['it']: x['id'] for x in strings}
LANGS = {
 'en': dict(code='EN', locale='en_GB', intl='en-GB', ld='en', name='English'),
 'fr': dict(code='FR', locale='fr_CH', intl='fr-CH', ld='fr-CH', name='Français'),
 'de': dict(code='DE', locale='de_CH', intl='de-CH', ld='de-CH', name='Deutsch'),
}
EXTRA = {  # stringhe dinamiche del JavaScript non presenti nel codice HTML
 'en': dict(anno=' CHF per year', g=['Good morning', 'Good afternoon', 'Good evening']),
 'fr': dict(anno=' CHF par an', g=['Bonjour', 'Bon après-midi', 'Bonsoir']),
 'de': dict(anno=' CHF pro Jahr', g=['Guten Morgen', 'Guten Tag', 'Guten Abend']),
}
TITLES = {'en': 'Celera CH: delivery notes & time tracking for Ticino SMEs', 'fr': 'Celera CH : bons de livraison et pointage pour PME tessinoises', 'de': 'Celera CH: Lieferscheine und Zeiterfassung für Tessiner KMU'}
MANUAL = {
 'en': {'1 bollettino mandato in ufficio': '1 delivery note sent to the office', 'Bollettino 0148 pronto da fatturare': 'Delivery note 0148 ready to invoice', 'Rete tornata': 'Back online'},
 'fr': {'1 bollettino mandato in ufficio': '1 bon de livraison envoyé au bureau', 'Bollettino 0148 pronto da fatturare': 'Bon de livraison 0148 prêt à facturer', 'Rete tornata': 'Réseau rétabli'},
 'de': {'1 bollettino mandato in ufficio': '1 Lieferschein ans Büro gesendet', 'Bollettino 0148 pronto da fatturare': 'Lieferschein 0148 bereit zum Fakturieren', 'Rete tornata': 'Netz wieder da'},
}
def esc_js(t): return json.dumps(t)[1:-1]
def esc_js_single(t): return json.dumps(t)[1:-1].replace("'", "\\'")
def uni(t): return ''.join(c if ord(c) < 128 else '\\u%04x' % ord(c) for c in t)
def dec(t):
    try: return json.loads('"' + t + '"')
    except Exception: return t

hend = src.find('</head>'); hend = src.find('</head>', hend + 1)
head, body = src[:hend], src[hend:]

def build(lang):
    L = LANGS[lang]
    T = json.load(open(f'{I}/{lang}.json', encoding='utf-8'))
    tr = lambda it: T[str(by_it[it])]
    # mappa chiave grezza -> traduzione
    raw2 = {}
    for sid, key in ids.items():
        if key.startswith('__extra__'): continue
        raw2[key] = T[sid]
    raw2.update(MANUAL[lang])
    # --- HEAD ---
    h = head.replace('<html lang="it-CH">', '<html lang="%s">' % L['ld'], 1)
    title = TITLES[lang]
    desc = tr('Celera è la suite in italiano per le PMI del Ticino: bollettini di consegna digitali, timbrature e rilevamento delle ore dal telefono, dati in Svizzera. Primo mese gratis, prenota una demo.')
    kw = tr('software bollettini di consegna, bollettino di consegna digitale, timbrature digitali, rilevamento presenze, registrazione ore di lavoro, app timbratura dipendenti, software PMI Ticino, gestionale PMI Ticino, software trasporti Ticino, software per autotrasportatori, digitalizzazione PMI, gestione ore e consegne, software svizzero dati in Svizzera, Lugano, Bellinzona, Locarno, Mendrisio, Chiasso, Celera')
    a = lambda t: html.escape(t, quote=True)
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(title), h, 1)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + a(desc), h, 1)
    h = re.sub(r'(<meta name="keywords" content=")[^"]*', lambda m: m.group(1) + a(kw), h, 1)
    h = h.replace('og:site_name" content="Celera"','og:site_name" content="Celera CH"')
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + a(title), h, 1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + a(desc), h, 1)
    h = re.sub(r'(<meta name="twitter:title" content=")[^"]*', lambda m: m.group(1) + a(title), h, 1)
    h = re.sub(r'(<meta name="twitter:description" content=")[^"]*', lambda m: m.group(1) + a(desc), h, 1)
    h = h.replace('content="it_CH"', 'content="%s"' % L['locale'])
    h = h.replace('<link rel="canonical" href="https://celera.ch/">', '<link rel="canonical" href="https://celera.ch/%s/">' % lang)
    h = h.replace('<meta property="og:url" content="https://celera.ch/">', '<meta property="og:url" content="https://celera.ch/%s/">' % lang)
    # JSON-LD
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    ld = json.loads(m.group(1))
    for o in ld:
        if o.get('inLanguage'): o['inLanguage'] = L['ld']
        if o['@type'] in ('Organization', 'WebSite'): o['alternateName'] = ['Celera CH', 'celera.ch']
        if o['@type'] == 'SoftwareApplication': o['description'] = desc
        if o['@type'] == 'FAQPage':
            qs = [('Serve installare qualcosa?', 'No. Celera funziona dal browser e dal telefono, anche senza rete: i dati si sincronizzano appena torna il segnale.'),
                  ('Posso partire con un solo modulo?', 'Sì. Aggiungi gli altri quando ti servono, senza rifare nulla. I dati sono già collegati.'),
                  ('Dove sono salvati i dati?', 'In Svizzera. [Da confermare: fornitore dei server e backup]'),
                  ('E se il mio fiduciario usa un altro programma?', 'Esporti ore e documenti in un clic, nel formato che gli serve.'),
                  ('Quanto dura il contratto?', 'Mensile, disdici quando vuoi. Con il pagamento annuale due mesi sono gratis.')]
            o['mainEntity'] = [{'@type': 'Question', 'name': tr(q), 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'\s*\[[^\]]*\]', '', tr(ans)).strip()}} for q, ans in qs]
    h = h.replace(m.group(0), '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False))
    alt = '<link rel="alternate" hreflang="it" href="https://celera.ch/">' + ''.join('<link rel="alternate" hreflang="%s" href="https://celera.ch/%s/">' % (x, x) for x in LANGS) + '<link rel="alternate" hreflang="x-default" href="https://celera.ch/">'
    h = h.replace('<link rel="canonical"', alt + '<link rel="canonical"', 1)
    # --- BODY ---
    parts = re.split(r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>)', body, flags=re.S)
    def fit(orig, t):
        lead = re.match(r'\s*', orig).group(0); trail = re.search(r'\s*$', orig).group(0)
        tl = re.match(r'\s*', t).group(0); tt = re.search(r'\s*$', t).group(0)
        return (lead or tl) + t.strip() + (trail or tt)
    out = []
    for p in parts:
        if p.startswith('<style'): out.append(p); continue
        if p.startswith('<script'):
            if 'ld+json' in p[:80]: out.append(p); continue
            def sub_js(m):
                k = m.group(1).strip()
                if k in raw2: return '>' + fit(m.group(1), esc_js(raw2[k])) + '<'
                return m.group(0)
            p = re.sub(r'>([^<>{};]+?)<', sub_js, p)
            # stringhe dinamiche
            ex = EXTRA[lang]
            p = p.replace("'it-CH'", "'%s'" % L['intl'])
            p = p.replace("'Buongiorno'", "'%s'" % ex['g'][0]).replace("'Buon pomeriggio'", "'%s'" % ex['g'][1]).replace("'Buonasera'", "'%s'" % ex['g'][2])
            p = p.replace("' CHF all’anno'", "'%s'" % uni(ex['anno'])).replace("' CHF all’anno'", "'%s'" % uni(ex['anno']))
            p = p.replace("'2 mesi gratis'", "'%s'" % esc_js_single(tr('2 mesi gratis')))
            p = p.replace("'Prezzo fisso'", "'%s'" % esc_js_single(tr('Prezzo fisso')))
            fa = tr('Firmato alle 17:02'); pre = fa[:fa.rfind('17:02')] if '17:02' in fa else fa + ' '
            p = p.replace("/^Firmato alle /", "/^" + re.escape(pre) + "/").replace("'Firmato alle '", "'%s'" % esc_js_single(pre))
            for it in ['Scrivi il tuo nome.', 'Scrivi il nome dell’azienda.', 'Controlla l’indirizzo email.', 'Per inviare serve accettare l’informativa sulla privacy.', 'Invio in corso…', 'Invio non riuscito. Riprova tra poco.', 'L’invio online non è ancora attivo. Riprova tra poco.']:
                for variant in (it, uni(it)):
                    p = p.replace("'%s'" % variant, "'%s'" % esc_js_single(tr(it)))
            tsub = tr('Nuova richiesta demo')
            p = p.replace("'Nuova richiesta demo: '", "'%s: '" % esc_js_single(tsub))
            ar = tr('Ciao {nome}, grazie per l’interesse in Celera. Abbiamo ricevuto la tua richiesta e ti richiamiamo entro un giorno lavorativo per fissare la demo. Il team Celera')
            pre_a, _, post_a = ar.partition('{nome}')
            p = re.sub(r"'Ciao '\+v\('nome'\)\.split\(' '\)\[0\]\+'[^']*'", lambda m: "'%s'+v('nome').split(' ')[0]+'%s'" % (esc_js_single(pre_a), esc_js_single(post_a)), p)
            out.append(p); continue
        def sub_t(m):
            k = html.unescape(m.group(1)).strip()
            if k in raw2: return '>' + fit(m.group(1), html.escape(raw2[k], quote=False)) + '<'
            return m.group(0)
        p = re.sub(r'>([^<>]+)<', sub_t, p)
        def sub_a(m):
            k = html.unescape(m.group(2)).strip()
            if k in raw2: return '%s="%s"' % (m.group(1), html.escape(raw2[k], quote=True))
            return m.group(0)
        p = re.sub(r'\b(placeholder|alt|title|aria-label)="([^"]+)"', sub_a, p)
        out.append(p)
    b = ''.join(out)
    # selettore lingua: etichetta corrente
    b = b.replace('aria-label="Lingua"', 'aria-label="%s"' % html.escape(T[str(by_it['Lingua'])]) if 'Lingua' in by_it else 'aria-label="Language"')
    b = b.replace('<span>IT</span></summary>', '<span>%s</span></summary>' % L['code'], 1)
    b = b.replace('<a href="/%s/" hreflang="%s">' % (lang, lang), '<a href="/%s/" hreflang="%s" aria-current="true">' % (lang, lang), 1)
    return h + b

for lang in LANGS:
    os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
    open(os.path.join(ROOT, lang, 'index.html'), 'w', encoding='utf-8').write(build(lang))
    print('built', lang)
