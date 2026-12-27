"""Cut and brighten a photo, or put a render next to it. Results show the number plate: scratch folder only, never in git.
python tools/photo.py crop DSC03638 OUT.jpg [x0,y0,x1,y1 as parts of 1] [gamma .5] [width 1400]
python tools/photo.py pair LEFT RIGHT OUT.jpg [height 900]"""
import sys,os
from PIL import Image,ImageOps
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));a=sys.argv[1:]
if a[0]=='crop':
    p=a[1] if os.path.exists(a[1]) else f'{R}/exterior/{a[1]}.JPG';i=ImageOps.exif_transpose(Image.open(p)).convert('RGB');b=[float(x) for x in (a[3] if len(a)>3 else '0,0,1,1').split(',')];g=float(a[4]) if len(a)>4 else .5;w=int(a[5]) if len(a)>5 else 1400
    i=i.crop((int(b[0]*i.width),int(b[1]*i.height),int(b[2]*i.width),int(b[3]*i.height)));i=i.resize((w,max(1,i.height*w//i.width)),Image.LANCZOS)
    Image.fromarray((255*(np.asarray(i)/255.)**g).astype('uint8')).save(a[2],quality=90)
else:
    h=int(a[4]) if len(a)>4 else 900;I=[Image.open(p).convert('RGB') for p in a[1:3]];I=[i.resize((i.width*h//i.height,h),Image.LANCZOS) for i in I];o=Image.new('RGB',(I[0].width+I[1].width+8,h),'red');o.paste(I[0],(0,0));o.paste(I[1],(I[0].width+8,0));o.save(a[3],quality=90)
