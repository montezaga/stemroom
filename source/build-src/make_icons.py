import sys, os
from PIL import Image, ImageDraw
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
BG=(14,17,22); AMBER=(242,169,59)
STEMS=[(255,111,145),(111,220,140),(76,201,240),(179,157,255)]
def draw(size, maskable=False, rounded=False):
    S=size*4
    im=Image.new('RGBA',(S,S),BG+(255,))
    d=ImageDraw.Draw(im)
    pad = S*0.22 if maskable else S*0.16
    # four stem bars, waveform-like heights
    heights=[0.62,0.86,0.48,0.72]
    n=4; gap=S*0.045; area=S-2*pad
    bw=(area-gap*(n-1))/n
    cy=S*0.5
    for i,(c,h) in enumerate(zip(STEMS,heights)):
        x0=pad+i*(bw+gap); hh=area*h
        d.rounded_rectangle([x0,cy-hh/2,x0+bw,cy+hh/2],radius=bw/2,fill=c+(255,))
    # amber playhead
    px=pad+area*0.53; lw=S*0.022
    d.rounded_rectangle([px-lw/2,pad*0.9,px+lw/2,S-pad*0.9],radius=lw/2,fill=AMBER+(255,))
    d.polygon([(px-S*0.05,pad*0.9-S*0.01),(px+S*0.05,pad*0.9-S*0.01),(px,pad*0.9+S*0.05)],fill=AMBER+(255,))
    im=im.resize((size,size),Image.LANCZOS)
    if rounded:
        m=Image.new('L',(size*4,size*4),0); ImageDraw.Draw(m).rounded_rectangle([0,0,size*4-1,size*4-1],radius=size*4*0.22,fill=255)
        im.putalpha(m.resize((size,size),Image.LANCZOS))
    return im
draw(180).convert('RGB').save(f'{out}/apple-touch-icon.png')
draw(192).convert('RGB').save(f'{out}/icon-192.png')
draw(512).convert('RGB').save(f'{out}/icon-512.png')
draw(512,maskable=True).convert('RGB').save(f'{out}/icon-maskable-512.png')
draw(1024).convert('RGB').save(f'{out}/icon-1024.png')
draw(64,rounded=True).save(f'{out}/favicon.png')
print('icons ok')
