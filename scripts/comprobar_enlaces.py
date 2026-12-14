# Comprueba enlaces e imágenes internos de docs/. Uso: python3 scripts/comprobar_enlaces.py docs/
# Los enlaces absolutos de 404.html (/alba.css…) son correctos en teots.org y salen como falsos rotos.
import os,re,sys,html
from urllib.parse import urlparse,unquote
root=sys.argv[1]
bad=[]; pages=[]
for d,_,fs in os.walk(root):
    if '/wp-content' in d or '/wp-includes' in d or '/editor' in d: continue
    for f in fs:
        if f.endswith('.html'): pages.append(os.path.join(d,f))
for p in sorted(pages):
    s=open(p,encoding='utf-8',errors='ignore').read()
    alba='alba.css' in s
    for m in re.finditer(r'(?:href|src|srcset|poster)="([^"]+)"',s):
        for u in m.group(1).split(','):
            u=u.strip().split(' ')[0]
            u=html.unescape(u)
            if not u or u.startswith(('#','http','mailto:','tel:','data:','javascript:','//','sms:')): continue
            path=unquote(u.split('#')[0].split('?')[0])
            t=os.path.normpath(os.path.join(os.path.dirname(p),path))
            if os.path.isdir(t): t=os.path.join(t,'index.html')
            if not os.path.exists(t): bad.append((alba,p[len(root):],u))
for b in bad: print(('ALBA ' if b[0] else 'WP   ')+b[1]+' -> '+b[2])
print(len(pages),'páginas',len(bad),'rotos')
