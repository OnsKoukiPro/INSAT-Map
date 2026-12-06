"""Build the README's paired SVG illustrations from the public campus snapshot."""
import base64
import collections
import html
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '.github/assets'
DATA = json.loads((ROOT / 'public/data/campus.json').read_text(encoding='utf8'))
FONTS = ''.join(
    f"@font-face{{font-family:{family};font-weight:300;src:url(data:font/woff2;base64,{base64.b64encode((ROOT / 'public/fonts' / filename).read_bytes()).decode()}) format('woff2')}}"
    for family, filename in [('Mono', 'mono-light.woff2'), ('Outfit', 'outfit-light.woff2')]
)


def text(x, y, value, size=16, color='fg', family='Mono', anchor='start'):
    return f'<text x="{x}" y="{y}" class="{family}" font-size="{size}" fill="{C[color]}" text-anchor="{anchor}">{html.escape(str(value))}</text>'


def reveal(content, key, delay=.15):
    return f'''<defs><filter id="blur-{key}" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="0"><set attributeName="stdDeviation" to="6" begin="0s"/><animate attributeName="stdDeviation" values="6;0" keyTimes="0;1" calcMode="spline" keySplines=".22 1 .36 1" begin="{delay}s" dur="1.1s" fill="freeze"/></feGaussianBlur></filter></defs><g filter="url(#blur-{key})"><set attributeName="opacity" to="0" begin="0s"/><animate attributeName="opacity" values="0;1" begin="{delay}s" dur="1.1s" fill="freeze"/><animateTransform attributeName="transform" type="translate" values="0 10;0 0" begin="{delay}s" dur="1.1s" fill="freeze"/>{content}</g>'''


def typed(x, y, value, size, color, key, delay=.5):
    # Outfit character advances measured in the browser before generation.
    widths = ADVANCES[value]
    padding = 7
    values = ';'.join(str(round(w + padding, 2)) for w in widths)
    cursor = ';'.join(str(round(x+w+2, 2)) for w in widths)
    times = ';'.join(str(round(i / len(widths), 5)) for i in range(len(widths)))
    duration = round(len(value)*.055, 3)
    return f'''<clipPath id="type-{key}"><rect x="{x-3}" y="{y-size*1.1}" width="{widths[-1]+padding}" height="{size*1.5}"><set attributeName="width" to="0" begin="0s"/><animate attributeName="width" values="{values}" keyTimes="{times}" calcMode="discrete" begin="{delay}s" dur="{duration}s" fill="freeze"/></rect></clipPath><g clip-path="url(#type-{key})">{text(x,y,value,size,color,'Outfit')}</g><rect x="{x}" y="{y-size*.75}" width="1.5" height="{size*.85}" fill="{C['blue']}" opacity="0"><set attributeName="opacity" to="1" begin="{delay}s"/><animate attributeName="x" values="{cursor}" keyTimes="{times}" calcMode="discrete" begin="{delay}s" dur="{duration}s" fill="freeze"/><set attributeName="opacity" to="0" begin="{delay+duration+.65}s"/></rect>'''


def line(x1,y1,x2,y2,color='line',dash=''):
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{C[color]}" stroke-width="1" {dash}/>'


def save(name, height, content, label):
    style = FONTS + '.Mono,.Outfit{font-weight:300;font-kerning:none;letter-spacing:-.01em}.Mono{font-family:Mono,monospace}.Outfit{font-family:Outfit,sans-serif}'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" fill="none" role="img" aria-label="{html.escape(label,quote=True)}"><style>{style}</style>{content}</svg>'
    ET.fromstring(svg)
    (OUT / f'{name}-{THEME}.svg').write_text(svg,encoding='utf8')


def campus(x,y,width,height):
    coords=[v for f in DATA['geometry']['features'] for v in f['geometry']['coordinates'][0]]
    min_lon,max_lon=min(v[0] for v in coords),max(v[0] for v in coords)
    min_lat,max_lat=min(v[1] for v in coords),max(v[1] for v in coords)
    # Project longitude at campus latitude; fit all source outlines inside the figure.
    longitude_scale=.8003
    scale=min((width-12)/((max_lon-min_lon)*longitude_scale),(height-12)/(max_lat-min_lat))
    dx=(width-(max_lon-min_lon)*longitude_scale*scale)/2
    dy=(height-(max_lat-min_lat)*scale)/2
    def point(lon,lat):return x+dx+(lon-min_lon)*longitude_scale*scale,y+height-dy-(lat-min_lat)*scale
    paths=[]
    for f in DATA['geometry']['features']:
        coords=f['geometry']['coordinates'][0]
        d='M'+'L'.join(f'{a:.2f} {b:.2f}' for a,b in [point(*p) for p in coords])+'Z'
        color='blue' if f['properties']['kind']=='campus' else 'line'
        paths.append(f'<path d="{d}" stroke="{C[color]}" stroke-width="1"/>')
    for p in DATA['places']:
        a,b=point(p['lon'],p['lat']); color='green' if p['category']=='Espaces verts' else 'blue'
        paths.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="2.6" fill="{C[color]}"/>')
    return ''.join(paths)


ADVANCES=json.loads((ROOT/'scripts/text-advances.json').read_text())
for THEME in ['dark','light']:
    C=dict(fg='#ededed' if THEME=='dark' else '#111111',muted='#8b949e' if THEME=='dark' else '#6e6e73',line='#30363d' if THEME=='dark' else '#d2d2d7',blue='#58a6ff' if THEME=='dark' else '#2563eb',green='#3fb950' if THEME=='dark' else '#238636',red='#ef4444',bg='#0d1117' if THEME=='dark' else '#ffffff')
    banner=reveal(text(0,28,'INSAT MAP / CAMPUS EXPLORER',13,'blue'),'eyebrow')
    banner+=typed(-2,132,'Find your way.',72,'fg','hero')
    banner+=reveal(text(0,184,'A campus to explore. A place to find.',20,'muted','Outfit'),'sub',1.4)
    banner+=reveal(text(0,220,'Tunis · Open data · No account needed',16,'muted'),'meta',1.6)
    x=0
    for i,(name,label) in enumerate([('leaflet','Leaflet'),('javascript','JavaScript'),('vercel','Vercel')]):
        logo=ET.parse(OUT/'icons'/f'{name}.svg').getroot()
        path=next(e.get('d') for e in logo if e.tag.endswith('path'))
        w=47+7.5*len(label)
        badge=f'<rect x="{x}" y="288" width="{w}" height="34" rx="4" stroke="{C["line"]}"/><path transform="translate({x+12} 298) scale(.5833)" d="{path}" fill="{C["fg"]}"/>'+text(x+34,310,label,12)
        banner+=reveal(badge,f'badge{i}',1.9+i*.1);x+=w+10
    banner+=reveal(campus(888,10,270,330),'campus',.5)
    save('banner',372,banner,'INSAT Map: Find your way. Public campus explorer in Tunis.')
    stats=''
    for i,(value,label) in enumerate([('39','MAPPED PLACES'),('4','CATEGORIES'),('22','LOCAL OUTLINES'),('0','ACCOUNTS NEEDED')]):
        x=28+i*300
        stats+=typed(x,88,value,54,'fg',f'n{i}',.6+i*.2)
        stats+=reveal(text(x,128,label,14,'muted'),f'l{i}',1+i*.2)
        if i:stats+=line(x-28,34,x-28,130)
    save('stats',155,stats,'39 public places, four categories, 22 local map outlines, zero accounts needed.')
    for name,index,label,title in [('s1','01','EXPERIENCE','From search to place.'),('s2','02','OPEN CAMPUS DATA','A campus, mapped.')]:
        content=reveal(text(0,26,f'{index} / {label}',13,'blue'),'section')
        content+=typed(-2,100,title,56,'fg','heading')
        content+=line(650,88,1192,88)+f'<circle cx="1196" cy="88" r="3.5" stroke="{C["blue"]}"/>'
        save(name,136,content,title)
    pipeline=''
    drawings=[
        '<circle cx="80" cy="72" r="25"/><path d="m99 91 22 22M38 138h160m-160 12h115"/>',
        '<path d="M69 56h62v78H69ZM48 73H36v78h62v-10m44-102h12v78h-12M79 76h42M79 89h32M79 102h38"/>',
        '<path d="m45 135 45-17 40 17 45-17V50l-45 17-40-17-45 17Zm45-17V50m40 85V67"/><circle cx="130" cy="85" r="6"/>',
        '<path d="M44 78h95m-20-20 20 20-20 20M44 123h95m-20-20 20 20-20 20"/>',
    ]
    for i,(title,caption,drawing) in enumerate(zip(['Search','Choose','Locate','Go'],['Names + categories','39 public places','Source-linked pins','External directions'],drawings)):
        x=i*300
        pipeline+=reveal(f'<g transform="translate({x+32} 0)" stroke="{C["fg"]}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">{drawing}</g>'+text(x+28,204,title,26,'fg','Outfit')+text(x+28,238,caption,14,'muted'),f'step{i}',.3+i*.2)
        if i<3:
            pipeline+=line(x+225,90,x+283,90,'line', 'stroke-dasharray="3 6"')
            pipeline+=f'<circle cx="{x+225}" cy="90" r="2.5" fill="{C["blue"]}"><animate attributeName="cx" values="{x+225};{x+283}" dur="2s" begin="{i*.4}s" repeatCount="indefinite"/></circle>'
    save('pipeline',278,pipeline,'Search, choose a place, locate its pin, and open external directions.')
    counts=collections.Counter(p['category'] for p in DATA['places'])
    coverage=campus(24,15,365,440)
    labels=[('Études','Studies','blue'),('Vie étudiante','Campus life','blue'),('Espaces verts','Green spaces','green'),('Services','Services','red')]
    for i,(category,label,color) in enumerate(labels):
        y=60+i*91;count=counts[category];w=count/39*480
        coverage+=reveal(text(460,y,label,18)+text(1164,y,str(count),26,'fg','Outfit','end'),f'cat{i}',.3+i*.2)
        coverage+=line(460,y+23,1164,y+23)
        coverage+=f'<rect x="460" y="{y+20}" width="{w}" height="6" fill="{C[color]}"><animate attributeName="width" values="0;{w}" dur="1.1s" begin="{.6+i*.15}s" fill="freeze"/></rect>'
    coverage+=text(460,440,'Public map snapshot · 06 DEC 2026',14,'muted')
    save('coverage',475,coverage,'Public map snapshot by category: 14 studies, 11 campus life, 10 green spaces, four services.')

def picture(name,alt):
    prefix='https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/'
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="{prefix}{name}-dark.svg"><img src="{prefix}{name}-light.svg" alt="{alt}" width="100%"></picture>'

readme='\n\n'.join([
picture('banner','INSAT Map · Find your way. Public campus explorer in Tunis.'),
'[Explore the campus ↗](https://insat-map.vercel.app)',
picture('stats','39 places · 4 categories · 22 local outlines · No account needed'),
picture('s1','01 / Experience · From search to place.'),
picture('pipeline','Search, choose a place, locate its pin, open external directions.'),
'<a href="https://insat-map.vercel.app"><img src=".github/assets/campus-desktop.png" alt="INSAT Map desktop: searchable campus places and an attributed OpenStreetMap background" width="100%"></a>',
picture('s2','02 / Open campus data · A campus, mapped.'),
picture('coverage','39 public places: 14 studies, 11 campus life, 10 green spaces and 4 services.'),
'> Public OpenStreetMap snapshot. Place names and coordinates may change. Directions open an external planner.',
'''<details>
<summary>Run it</summary>

```bash
git clone https://github.com/OnsKoukiPro/INSAT-Map.git
cd INSAT-Map
python -m http.server 4173 --directory public
```

Open **http://localhost:4173**. No API key, account or database needed. Background map tiles require internet.

```bash
node scripts/verify.mjs
```

</details>''',
'''<details>
<summary>Deployment, data & original project</summary>

Vercel serves **public/** from branch **Main**, using the repository's `vercel.json`. No build step.

| Source | Role |
| :-- | :-- |
| [Campus snapshot](public/data/campus.json) | Source-linked OSM places and outlines · ODbL |
| [Deployment notes](docs/deployment.md) | Recovery, hosting and legacy limitations |
| [Original ArcGIS export](https://github.com/OnsKoukiPro/INSAT-Map/tree/fc5a93fdb7/cdn/1) | Historical Experience Builder version |

The original PHP/MySQL account and comment flows remain archived outside the public deployment. The original ArcGIS map is inaccessible publicly; this demo uses OpenStreetMap.

Leaflet: BSD-2-Clause. JetBrains Mono & Outfit: SIL OFL. Tool logos: [Simple Icons](https://simpleicons.org/), CC0. Map data and screenshot: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

</details>''',
])+'\n'
(ROOT/'README.md').write_text(readme,encoding='utf8')
print('Generated 12 paired-theme SVG assets and README.')
