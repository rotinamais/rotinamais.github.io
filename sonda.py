import urllib.request,re,concurrent.futures as c
F='''https://www.infomoney.com.br/feed/
https://www.infomoney.com.br/mercados/feed/
https://www.infomoney.com.br/minhas-financas/feed/
https://www.infomoney.com.br/economia/feed/
https://www.cnnbrasil.com.br/feed/
https://www.cnnbrasil.com.br/economia/feed/
https://www.cnnbrasil.com.br/entretenimento/feed/
https://feeds.folha.uol.com.br/mercado/rss091.xml
https://feeds.folha.uol.com.br/ilustrada/rss091.xml
https://feeds.folha.uol.com.br/tec/rss091.xml
https://feeds.folha.uol.com.br/esporte/rss091.xml
https://g1.globo.com/rss/g1/economia/
https://g1.globo.com/rss/g1/pop-arte/
https://g1.globo.com/rss/g1/pop-arte/cinema/
https://g1.globo.com/rss/g1/tecnologia/
https://g1.globo.com/rss/g1/mg/triangulo-mineiro/
https://g1.globo.com/rss/g1/minas-gerais/
https://g1.globo.com/rss/g1/mg/grande-minas/
https://ge.globo.com/rss/ge/
https://ge.globo.com/rss/ge/futebol/times/cruzeiro/
https://feeds.bbci.co.uk/portuguese/rss.xml
https://www.estadao.com.br/arc/outboundfeeds/feeds/rss/sections/economia/
https://www.omelete.com.br/rss
https://variety.com.br/feed/
https://cinepop.com.br/feed/
https://www.adorocinema.com/rss/noticias.xml
https://www.papelpop.com/feed/
https://rollingstone.com.br/feed/
https://tecnoblog.net/feed/
https://olhardigital.com.br/feed/
https://contigo.com.br/feed
https://caras.com.br/feed
https://revistaquem.globo.com/rss/quem/
https://noticiasdatv.uol.com.br/rss
https://natelinha.uol.com.br/rss
https://www.metropoles.com/feed
https://www.metropoles.com/entretenimento/televisao/feed
https://ibram.org.br/feed/
https://www.inthemine.com.br/site/feed/
https://www.minerabrasil.com.br/feed/
https://revistamineracao.com.br/feed/
https://conexaomineral.com.br/feed
https://www.moneytimes.com.br/feed/
https://exame.com/feed/
https://www.seudinheiro.com/feed/
https://agenciabrasil.ebc.com.br/rss/economia/feed.xml
https://agenciabrasil.ebc.com.br/rss/esportes/feed.xml
https://agenciabrasil.ebc.com.br/rss/cultura/feed.xml
https://www.vazante.net/feed/
https://vazante.net/feed/
https://vazante.net/rss
https://paracatu.net/feed/
https://paracatu.net/rss
https://www.paracatunews.com.br/feed/
https://www.patoshoje.com.br/rss
https://patoshoje.com.br/feed
https://www.patos1.com.br/rss
https://www.patos1.com.br/feed
https://patosnoticias.com.br/feed/
https://www.unainet.com.br/feed/
https://jpagora.com/feed/
https://www.joaopinheiroagora.com.br/feed/
https://triangulonoticias.com/feed/
https://clubenoticia.com.br/feed/
https://www.agenciaminas.mg.gov.br/rss
https://www.itatiaia.com.br/feed/
https://www.em.com.br/rss/noticia/gerais/rss.xml
https://www.otempo.com.br/rss'''.split()
def t(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; FiqueLigado/1.0; +https://rotinamais.github.io/fique-ligado/)'}),timeout=20);b=r.read(3000000).decode('utf8','ignore')
        it=re.findall(r'<(?:item|entry)[\s>].*?</(?:item|entry)>',b,re.S);x=it[0] if it else ''
        d=(re.search(r'<(?:pubDate|published|dc:date)>(.*?)<',x) or [0,''])[1]
        ti=re.sub(r'<!\[CDATA\[|\]\]>','',(re.search(r'<title[^>]*>(.*?)</title>',x,re.S) or [0,''])[1]).strip()[:60]
        im='media' if '<media:' in x else 'encl' if '<enclosure' in x else 'img' if '<img' in x or '&lt;img' in x else '-'
        return f'SONDA {len(it):3} {im:5} {d[:25]:25} {u} | {ti}'
    except Exception as e:return f'SONDA   X {str(e)[:50]} {u}'
for l in c.ThreadPoolExecutor(12).map(t,F):print(l)
