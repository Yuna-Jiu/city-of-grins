"""Bundle the local panoramas, low-res fallback views and navigation into one offline HTML file."""
from pathlib import Path
from PIL import Image
from io import BytesIO
import base64,json,sys
here=Path(__file__).resolve().parent
root=here.parent
work=root/'work'
test='draft' in sys.argv
low=work/'pano-drafts'
folder=low if test else work/'panos'
views=root/'views'
def jpg(path,sz,quality):
    out=BytesIO()
    with Image.open(path) as img:
        img.thumbnail(sz,Image.Resampling.LANCZOS)
        img.convert('RGB').save(out,format='JPEG',quality=quality,optimize=True,subsampling=0)
    return out.getvalue()
def uri(b):return 'data:image/jpeg;base64,'+base64.b64encode(b).decode('ascii')
items=[
    (1,'小艇',65.0,1.6),
    (9,'海堤',89.0,16.2),
    (2,'滨海路',82.5,7.8),
    (4,'林荫道',77.0,2.4),
    (3,'树下',74.6,-13.55),
    (5,'冷饮摊',78.0,-3.6),
    (8,'三楼阳台',79.0,-17.4)
]
places=[]
for num,name,angle,pitch in items:
    poster=views/('Sundaze-%02d.png'%num)
    if test:
        for prefix in ['h','v','e','d']:
            if (work/(prefix+'%02d.png'%num)).exists():
                poster=work/(prefix+'%02d.png'%num)
                break
    path=folder/('pano-%02d.jpg'%num)
    with Image.open(path) as check:assert check.width==check.height*2
    places.append(dict(id=num,name=name,pitch=pitch,angle=angle,thumb=uri(jpg(poster,(320,180),88)),poster=uri(jpg(poster,(1920,1080),90)),pan=uri(path.read_bytes())))
target=work/'tour-testing.html' if test else root/'Sundaze-360.html'
html=(here/'tour.html').read_text(encoding='utf-8-sig')
assert html.count('__PLACES__')==1
html=html.replace('__CLAY__',uri(jpg(views/'Sundaze-03C.png',(3840,2160),93)))
html=html.replace('__COLOR__',uri(jpg(views/'Sundaze-03.png',(3840,2160),93)))
target.write_text(html.replace('__PLACES__',json.dumps(places,ensure_ascii=False,separators=(',',':'))),encoding='utf-8')
print(target,len(places),target.stat().st_size)
