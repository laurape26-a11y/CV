"""Publica las entradas del blog que ya tienen fecha.
Uso: python3 _cola/publica.py   (desde la raíz de la web)
Lee _cola/cola.json. Cada entrada con fecha de hoy o anterior pasa de _cola/ a blog/,
se añade la primera en blog/index.html y se apunta en sitemap.xml."""
import json,os,re,sys,datetime
try:
    import zoneinfo;TZ=zoneinfo.ZoneInfo('Europe/Madrid')
except Exception: TZ=None
URL='https://laurapociello.com/'
NOIDX='<meta name="robots" content="noindex">'
def lee(p): return open(p,encoding='utf-8').read()
def pon(p,t): open(p,'w',encoding='utf-8',newline='').write(t)
def publica(raiz='.',hoy=None):
    hoy=hoy or datetime.datetime.now(TZ).date().isoformat()
    cola=os.path.join(raiz,'_cola');lista=os.path.join(cola,'cola.json')
    if not os.path.exists(lista): return []
    hechas=[]
    for a in sorted(json.loads(lee(lista)),key=lambda a:a['f']):
        org=os.path.join(cola,a['s']+'.html');dst=os.path.join(raiz,'blog',a['s']+'.html')
        if a['f']>hoy or not os.path.exists(org): continue
        pon(dst,lee(org).replace(NOIDX,''));os.remove(org)
        p=os.path.join(raiz,'blog','index.html');t=lee(p)
        if 'href="'+a['s']+'.html"' not in t:
            assert '<div class="bg">' in t,'No encuentro la lista del blog'
            pon(p,t.replace('<div class="bg">','<div class="bg">'+a['card'],1))
        p=os.path.join(raiz,'sitemap.xml');t=lee(p);u=URL+'blog/'+a['s']+'.html'
        if u not in t: t=t.replace('</urlset>','<url><loc>'+u+'</loc><lastmod>'+a['f']+'</lastmod></url></urlset>')
        pon(p,re.sub(r'(<loc>'+re.escape(URL)+r'blog/</loc><lastmod>)[^<]*',r'\g<1>'+a['f'],t))
        hechas.append(a['s'])
    return hechas
if __name__=='__main__':
    h=publica('.',sys.argv[1] if len(sys.argv)>1 else None)
    print('Publicadas:',', '.join(h) if h else 'ninguna')
