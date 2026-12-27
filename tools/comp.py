from PIL import Image,ImageFilter,ImageChops
import sys,os
P=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'preview')
S=sys.argv[1]
R={'left':(-60,370,22,146,-110,390),'front':(-90,90,24,80,-110,110),'rear':(-85,85,28,142,-110,110)}
def crop(n):
    h0,h1,v0,v1,m0,m1=R[n];im=Image.open(f'{S}/ov_{n}.png')
    b=((h0-m0)*4,(165-v1)*4,(h1-m0)*4,(165-v0)*4);c=im.crop(b);w=Image.new('RGB',c.size,(255,255,255));w.paste(c,(0,0),c);return w
for n in R:
    m=crop(n);p=Image.open(f'{P}/ortho_{n}.png').convert('RGB').resize(m.size)
    e=m.convert('L').filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>28 else 0)
    o=p.copy();o.paste((255,0,255),(0,0),e)
    out=Image.new('RGB',(m.width,m.height*2+6));out.paste(o,(0,0));out.paste(m,(0,m.height+6));out.save(f'{S}/cmp_{n}.png');print(out.size)
