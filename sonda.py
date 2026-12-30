import urllib.request,re,concurrent.futures as c
F='''https://correioregional.net/feed/
https://correioregional.net/category/vazante/feed/
https://www.vz1.com.br/feed
https://www.vz1.com.br/rss
https://www.vz1.com.br/rss.xml
https://www.vz1.com.br/feed.xml
https://www.vz1.com.br/rss/noticias
https://www.vz1.com.br/sitemap.xml
https://www.vz1.com.br/robots.txt'''.split()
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

for u in('https://www.vz1.com.br/','https://patosnoticias.com.br/feed/','https://www.vz1.com.br/robots.txt','https://correioregional.net/feed/'):
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; FiqueLigado/1.0)'}),timeout=20).read().decode('utf8','ignore')
        print('SONDA',u,len(b));
        for m in re.findall(r'<link[^>]+(?:rss|atom)[^>]*>|href="[^"]*(?:rss|feed)[^"]*"',b)[:6]:print('SONDA  ',m)
        x=re.search(r'<item.*?</item>',b,re.S);print('SONDA  ',re.sub(r'\s+',' ',x[0])[:700] if x else b[:300].replace(chr(10),' / '))
    except Exception as e:print('SONDA',u,e)
