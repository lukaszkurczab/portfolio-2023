# makes page.png: pencil wireframes for the notebook, no words
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rng=np.random.default_rng(11)
# notebook spread: faint dot grid + pencil wireframes, no words
S=1600; p=Image.new('RGB',(S,1120),(236,230,216)); d=ImageDraw.Draw(p)
for i in range(30,S,32):
    for j in range(30,1120,32): d.ellipse([i-1.5,j-1.5,i+1.5,j+1.5],fill=(176,172,164))
ink=(70,72,80)
def ln(a,b,w=4):
    n=14; pts=[(a[0]+(b[0]-a[0])*t/n+rng.normal(0,1.3),a[1]+(b[1]-a[1])*t/n+rng.normal(0,1.3)) for t in range(n+1)]; d.line(pts,fill=ink,width=w,joint='curve')
def box(x,y,w,h,k=4):
    for a,b in (((x-4,y),(x+w+5,y)),((x+w,y-4),(x+w,y+h+4)),((x+w+3,y+h),(x-3,y+h)),((x,y+h+4),(x,y-5))): ln(a,b,k)
def screen(x,y):
    box(x,y,250,520); ln((x+25,y+50),(x+150,y+50),6)
    for k in range(3): box(x+25,y+95+k*85,200,62,3); ln((x+45,y+126+k*85),(x+110+rng.integers(0,90),y+126+k*85),3)
    box(x+25,y+420,200,60); 
    for k in range(7): ln((x+30+k*28,y+478),(x+52+k*28,y+424),2)
screen(120,180); screen(460,180); ln((375,400),(455,400)); ln((432,385),(455,400)); ln((432,415),(455,400))
for k in range(9): ln((900,220+k*62),(900+rng.integers(330,560),220+k*62),3)
box(900,820,480,190); ln((1060,820),(1060,1010),3)
p.save('page.png')
