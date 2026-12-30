"""Fique Ligado: lê os canais RSS e grava noticias.json (título, resumo curto e link para o site original)."""
import concurrent.futures as cf, hashlib, html, json, re, sys, time, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

G1 = 'https://g1.globo.com/rss/g1/'
FOLHA = 'https://feeds.folha.uol.com.br/%s/rss091.xml'
EBC = 'https://agenciabrasil.ebc.com.br/rss/%s/feed.xml'
REG = 'Minha região'
# (fonte, endereço, categoria) — categoria None: só entra se falar da região;
# dicionário: a categoria vem do endereço da matéria, o resto é ignorado
CANAIS = [
    ('Correio Regional', 'https://correioregional.net/category/vazante/feed/', REG),
    ('Correio Regional', 'https://correioregional.net/feed/', REG),
    ('VZ1 Notícias', 'https://www.vz1.com.br/rss.xml', None),  # republica O Vazantino
    ('Patos Hoje', 'https://patoshoje.com.br/latest/feed/', REG),
    ('Paracatu News', 'https://paracatunews.com.br/rss.xml', None),
    ('JP Agora', 'https://jpagora.com/feed/', REG),
    ('Clube Notícia', 'https://clubenoticia.com.br/feed/', REG),
    ('Paracatu.net', 'https://paracatu.net/feed/', REG),
    ('g1 Triângulo', G1 + 'mg/triangulo-mineiro/', None),
    ('g1 Grande Minas', G1 + 'mg/grande-minas/', None),
    ('Agência Minas', 'https://www.agenciaminas.mg.gov.br/rss', None),
    ('InfoMoney', 'https://www.infomoney.com.br/feed/', {'/mercados/': 'Mercado Financeiro', '/onde-investir/': 'Finanças', '/minhas-financas/': 'Finanças', '/economia/': 'Economia', '/business/': 'Economia'}),
    ('CNN Brasil', 'https://www.cnnbrasil.com.br/feed/', {'/economia/': 'Economia', '/entretenimento/': 'Fama', '/esportes/': 'Esportes', '/tecnologia/': 'Tecnologia'}),
    ('Seu Dinheiro', 'https://www.seudinheiro.com/feed/', 'Finanças'),
    ('Money Times', 'https://www.moneytimes.com.br/feed/', 'Mercado Financeiro'),
    ('Folha de S.Paulo', FOLHA % 'mercado', 'Economia'),
    ('Estadão', 'https://www.estadao.com.br/arc/outboundfeeds/feeds/rss/sections/economia/', 'Economia'),
    ('g1', G1 + 'economia/', 'Economia'),
    ('Agência Brasil', EBC % 'economia', 'Economia'),
    ('In the Mine', 'https://www.inthemine.com.br/site/feed/', 'Mineração'),
    ('Minera Brasil', 'https://www.minerabrasil.com.br/feed/', 'Mineração'),
    ('Revista Mineração', 'https://revistamineracao.com.br/feed/', 'Mineração'),
    ('CinePOP', 'https://cinepop.com.br/feed/', 'Cinema'),
    ('g1', G1 + 'pop-arte/cinema/', 'Cinema'),
    ('CARAS', 'https://caras.com.br/feed', 'Fama'),
    ('Contigo!', 'https://contigo.com.br/feed', 'Fama'),
    ('Rolling Stone Brasil', 'https://rollingstone.com.br/feed/', 'Artista'),
    ('Papelpop', 'https://www.papelpop.com/feed/', 'Artista'),
    ('g1', G1 + 'pop-arte/', 'Artista'),
    ('Metrópoles', 'https://www.metropoles.com/entretenimento/televisao/feed', 'TV'),
    ('Folha de S.Paulo', FOLHA % 'ilustrada', 'Bastidores'),
    ('Tecnoblog', 'https://tecnoblog.net/feed/', 'Tecnologia'),
    ('Olhar Digital', 'https://olhardigital.com.br/feed/', 'Tecnologia'),
    ('g1', G1 + 'tecnologia/', 'Tecnologia'),
    ('ge Cruzeiro', 'https://ge.globo.com/rss/ge/futebol/times/cruzeiro/', 'Esportes'),
    ('Folha de S.Paulo', FOLHA % 'esporte', 'Esportes'),
    ('Agência Brasil', EBC % 'esportes', 'Esportes'),
]
CIDADES = re.compile(r'\b(Vazante|Paracatu|Una[ií]|Patos de Minas|João Pinheiro|Guarda-Mor|Lagamar|Lagoa Grande|Presidente Olegário|Coromandel|Noroeste de Minas|Noroeste Mineiro|VAZANTE|PARACATU|UNA[IÍ]|PATOS DE MINAS|JOÃO PINHEIRO|GUARDA-MOR|LAGAMAR|LAGOA GRANDE|PRESIDENTE OLEGÁRIO|COROMANDEL|NOROESTE DE MINAS|NOROESTE MINEIRO)\b')
BOLSA = re.compile(r'ibovespa|\bB3\b|bolsa de valores|pregão|wall street|nasdaq|\bações\b', re.I)
MINA = re.compile(r'minera(ção|dora)|minério|\bVale \(?VALE3|\bNexa\b', re.I)
DIA = 864e5
RESUMO = 550
AGORA = int(time.time() * 1000)
POR_CANAL, POR_CATEGORIA, POR_REGIAO, MIN = 15, 24, 60, 20


def texto(s, n):
    s = html.unescape(html.unescape(s or ''))
    s = re.sub(r'<(script|style)\b.*?</\1>|<[^>]+>', ' ', s, flags=re.S | re.I)
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\s*(The post|O post) .*$', '', s)
    if len(s) <= n:
        return s
    # Corta no fim de uma frase; se não houver uma perto, corta na palavra
    f = max(s.rfind(x, 0, n) for x in ('. ', '! ', '? '))
    return s[:f + 1] if f > n * 0.55 else s[:n].rsplit(' ', 1)[0].rstrip(' ,.;:') + '…'


def data(s):
    s = (s or '').strip()
    try:
        d = parsedate_to_datetime(s)
        if d.tzinfo is None and s.endswith('-0000'):   # o g1 usa -0000 para dizer UTC
            d = d.replace(tzinfo=timezone.utc)
    except Exception:
        try:
            d = datetime.fromisoformat(s.replace('Z', '+00:00'))
        except Exception:
            return 0
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone(timedelta(hours=-3)))
    return min(int(d.timestamp() * 1000), AGORA)


def nome(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else ''


def baixar(url, limite=4_000_000):
    for vez in (1, 2):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; FiqueLigado/1.0; +https://rotinamais.github.io/fique-ligado/)'}), timeout=20)
            return r.read(limite).strip()
        except Exception:
            if vez == 2:
                raise
            time.sleep(3)


def materias(b):
    """Cada <item> do canal. Se o arquivo vier com defeito, aproveita os itens que estiverem inteiros."""
    if b'<!ENTITY' in b:
        raise ValueError('XML recusado')
    try:
        return [e for e in ET.fromstring(b).iter() if nome(e) in ('item', 'entry')]
    except ET.ParseError:
        out = []
        for m in re.findall(r'<item[\s>].*?</item>', b.decode('utf8', 'ignore'), re.S):
            m = re.sub(r'(</?)[\w-]+:(?=\w)', r'\1', m)          # tira os prefixos (media:, dc:…)
            m = re.sub(r'\s[\w-]+:[\w-]+="[^"]*"', '', m)
            campos = ''.join(x[0] for x in re.findall(r'(<(title|link|description|pubDate)\b[^>]*>.*?</\2>)', re.sub(r'<content\b.*?</content>', '', m, flags=re.S), re.S))
            foto = re.search(r'<content[^>]+url="(https://[^"]+)"', m)
            try:
                e = ET.fromstring('<item>' + campos + '</item>')
            except ET.ParseError:
                continue
            if foto:
                ET.SubElement(e, 'content', url=html.unescape(foto[1]), medium='image')
            out.append(e)
        if not out:
            raise
        return out


def completar(x):
    """Matéria local sem data ou sem foto: lê esses dois dados na própria página (só o cabeçalho dela)."""
    try:
        p = baixar(x['link'], 600_000).decode('utf8', 'ignore')
    except Exception:
        return
    def meta(n):
        for m in re.findall(r'<meta\b[^>]*>', p):
            if re.search(r'(property|name|itemprop)=["\']' + n + r'["\']', m):
                c = re.search(r'content=["\']([^"\']+)', m)
                if c:
                    return html.unescape(c[1])
        return ''
    if not x['data']:
        m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', p)
        x['data'] = data(meta('article:published_time') or meta('datePublished') or (m[1] if m else ''))
        if not x['data']:
            m = re.search(r'(\d{2})/(\d{2})/(20\d{2})(?:\D{1,12}(\d{1,2})[:h](\d{2}))?', re.sub(r'<[^>]+>', ' ', p[p.find('<h1'):]))
            if m:
                x['data'] = data(f'{m[3]}-{m[2]}-{m[1]}T{int(m[4] or 0):02}:{m[5] or "00"}:00')
    if not x['imagem']:
        i = meta('og:image')
        x['imagem'] = i if i.startswith('https://') and not re.search(r'logo|default|favicon', i, re.I) else ''


def ler(canal, antigas):
    fonte, url, cat = canal
    b = baixar(url)
    out = []
    for it in materias(b):
        c, img = {}, ''
        for e in it.iter():
            k = nome(e)
            if k == 'link' and e.get('href'):
                c.setdefault('link', e.get('href'))
            elif (k in ('content', 'thumbnail', 'enclosure')) and e.get('url'):
                if 'image' in (e.get('type') or e.get('medium') or 'image') and not img:
                    img = e.get('url')
            elif e.text and e.text.strip():
                c.setdefault(k, e.text.strip())
        cru = c.get('description', '') + c.get('encoded', '') + c.get('content', '')
        if not img:
            m = re.search(r'<img[^>]+src=["\']([^"\']+)', html.unescape(cru))
            img = html.unescape(m[1]) if m and not re.search(r'pixel|logo-?agencia|\.gif', m[1]) else ''
        t, l = texto(c.get('title'), 180), c.get('link', '')
        d = data(c.get('pubDate') or c.get('published') or c.get('date') or c.get('updated'))
        if not (t and re.match(r'https?://', l)):
            continue
        l = re.sub(r'^http:', 'https:', l)
        res = texto(c.get('description') or c.get('summary'), RESUMO)
        if len(res) < 200:                                # chamada muito curta: usa o começo do texto do canal
            res = max(res, texto(c.get('encoded') or c.get('content'), RESUMO), key=len)
        tudo = t + ' ' + res
        k = next((v for p, v in cat.items() if p in l), None) if isinstance(cat, dict) else cat
        if t.startswith('Previsão do tempo') and 'Vazante' not in t:
            continue
        if CIDADES.search(tudo):
            k = REG
        elif k in ('Economia', 'Finanças', 'Mercado Financeiro'):
            k = 'Mineração' if MINA.search(t) else 'Bolsa de Valores' if BOLSA.search(t) else k
        if not k or (d == 0 and k != REG) or d and AGORA - d > (30 if k == REG else 14 if k == 'Mineração' else 5) * DIA:
            continue
        out.append({'id': int(hashlib.sha256(l.encode()).hexdigest()[:12], 16), 'titulo': t, 'resumo': '' if res == t else res,
                    'fonte': fonte, 'categoria': k, 'link': l, 'imagem': img if img.startswith('https://') else '', 'data': d})
    out.sort(key=lambda x: -(x['data'] or AGORA))
    out = out[:POR_CANAL]
    for x in out:
        if x['categoria'] == REG and not (x['data'] and x['imagem']):
            v = antigas.get(x['id'])
            if v and v.get('lido'):
                x['lido'] = 1
                x['data'], x['imagem'] = x['data'] or v['data'], x['imagem'] or v['imagem']
            else:
                x['lido'] = 1
                completar(x)
    return [x for x in out if x['data'] and AGORA - x['data'] < 30 * DIA]


def main(saida, anterior):
    try:
        velhas = json.load(open(anterior, encoding='utf8'))['itens']
    except Exception:
        velhas = []
    antigas = {v['id']: v for v in velhas}
    tudo, falhas = [], []
    with cf.ThreadPoolExecutor(10) as ex:
        fs = {ex.submit(ler, c, antigas): c for c in CANAIS}
        for f in cf.as_completed(fs):
            c = fs[f]
            try:
                r = f.result()
                print(f'{len(r):3} {c[0]} {c[1]}')
                tudo += r
            except Exception as e:
                falhas.append(c[0])
                print(f'  X {c[0]} {c[1]} {str(e)[:80]}')
    # Canal fora do ar: mantém o que já tinha dele, sem envelhecer demais
    tudo += [v for v in velhas if v['fonte'] in falhas and AGORA - v['data'] < 3 * DIA]
    tudo.sort(key=lambda x: -x['data'])
    vistos, conta, itens = set(), {}, []
    # Vazante primeiro, para nunca ficar de fora quando a região tem muita notícia
    for x in sorted(tudo, key=lambda x: 'vazante' not in (x['titulo'] + x['resumo']).lower()):
        x.pop('destaque', None)
        t = re.sub(r'\W+', '', x['titulo'].lower())
        if x['id'] in vistos or t in vistos or conta.get(x['categoria'], 0) >= (POR_REGIAO if x['categoria'] == REG else POR_CATEGORIA):
            continue
        vistos |= {x['id'], t}
        conta[x['categoria']] = conta.get(x['categoria'], 0) + 1
        itens.append(x)
    itens.sort(key=lambda x: -x['data'])
    if len(itens) < MIN:
        sys.exit(f'Só {len(itens)} notícias: mantendo a lista anterior')
    # Destaques: um da região e dois de outros assuntos, recentes e com foto
    vz = next((x for x in itens if AGORA - x['data'] < 3 * DIA and 'vazante' in (x['titulo'] + x['resumo']).lower()
               and not x['titulo'].startswith('Previsão')), None)
    if vz:
        vz['destaque'] = True
    for grupo in ([] if vz else [REG], ['Mineração', 'Economia', 'Bolsa de Valores', 'Mercado Financeiro', 'Finanças'], ['Esportes', 'Tecnologia', 'Cinema', 'TV', 'Artista', 'Fama']):
        for x in itens:
            if x['categoria'] in grupo and x['imagem'] and AGORA - x['data'] < 3 * DIA:
                x['destaque'] = True
                break
    json.dump({'atualizado': AGORA, 'itens': itens}, open(saida, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(len(itens), conta, 'falhas:', falhas)


if __name__ == '__main__':
    main(*sys.argv[1:3])
