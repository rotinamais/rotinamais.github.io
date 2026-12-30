import urllib.request,re
from urllib.parse import urljoin
def g(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; FiqueLigado/1.0; +https://rotinamais.github.io/fique-ligado/)'}),timeout=20).read().decode('utf8','ignore')
for base in('https://paracatunews.com.br/','https://patoshoje.com.br/','https://www.patos1.com.br/','https://www.patosja.com.br/','https://patosagora.net/','https://www.vz1.com.br/','https://portalparacatu.com/'):
    c=[]
    try:
        b=g(base);print('SONDA',base,len(b))
        for m in re.findall(r'<link[^>]+(?:rss|atom)\+xml[^>]*>|<a[^>]+href="[^"]*(?:rss|feed)[^"]*"',b)[:6]:
            h=re.search(r'href="([^"]+)"',m)
            if h:c.append(urljoin(base,h[1]))
    except Exception as e:print('SONDA',base,e)
    for u in dict.fromkeys(c+[base+x for x in('rss.xml','feed/','rss','rss/','feed.xml','rss/noticias','rss/ultimas-noticias','index.xml','feeds/posts/default')]):
        try:
            b=g(u);it=re.findall(r'<(?:item|entry)[\s>].*?</(?:item|entry)>',b,re.S)
            if it:print('SONDA  OK',u,len(it),re.sub(r'\s+',' ',it[0])[:900])
        except Exception as e:
            if u in c:print('SONDA  X',u,e)
