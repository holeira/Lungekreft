"""Henter teksten om støttemedisiner fra Cytodose-dataene i medikamenter/index.html
og legger den i legemiddelkort/index.html (vises under «Teksten i kurdefinisjonen»).
Kjør fra roten av repoet etter hver Cytodose-oppdatering, og sammenlign med
malene (K og KURER) i legemiddelkort/index.html, som er skrevet for hånd.
"""
import json, re
def blokk(s, i): return re.compile(r'(<script type="application/json" id="%s">)(.*?)(</script>)' % i, re.S)
src = open('medikamenter/index.html', encoding='utf-8').read()
data = json.loads(blokk(src, 'cytodose-data').search(src).group(2))
NOKKEL = re.compile(r'premed|forbehandling|folsyre|folinsyre|b12|de[xk]s?ametason|deksametason|kvelden før|morgenen (før|etter)|pantoprazol|cetirizin|famotidin|ondansetron|akynzeo|afipran|olanzapin', re.I)
ut = {}
for k in data['kurer']:
    deler = []
    for f in k['info']:
        t = re.sub(r'\n\s*\n+', '\n', f['tekst']).strip()
        if re.search(r'kvalme|allergiprosedyre|andre ordinasjoner', f['type'], re.I): deler.append(f['type'].strip(': ') + '\n' + t)
        else:
            l = [x.strip() for x in t.split('\n') if NOKKEL.search(x)]
            if l and not re.search(r'beredskap|infusjonsreaksjon', f['type'], re.I): deler.append(f['type'].strip(': ') + ' (utdrag)\n' + '\n'.join(l))
    for navn, felt in (('Legekommentar', 'legekommentar'), ('Sykepleierkommentar', 'sykepleierkommentar')):
        l = [x.strip() for x in k[felt].split('\n') if NOKKEL.search(x)]
        if l: deler.append(navn + ' (utdrag)\n' + '\n'.join(l))
    if deler: ut[k['navn']] = 'Versjon %s\n\n' % k['versjon'] + '\n\n'.join(deler)
sti = 'legemiddelkort/index.html'
s = open(sti, encoding='utf-8').read()
js = json.dumps(ut, ensure_ascii=False).replace('</', '<\\/')
s = blokk(s, 'cyto-utdrag').sub(lambda m: m.group(1) + js + m.group(3), s)
open(sti, 'w', encoding='utf-8').write(s)
navn = {k['navn'] for k in data['kurer']}
brukt = set(re.findall(r"\['([^']+)','[^']*','\w+'", s))
print(len(ut), 'utdrag. Ikke på kortet:', sorted(navn - brukt), 'Ukjent navn:', sorted(brukt - navn))
