#!/usr/bin/env python3
"""Original procedural 2x artwork. No pixels are sampled from the concept image.
Requires Pillow, numpy, and locally installed URW Base35 / PT Sans fonts.
"""
import math, random, json, hashlib, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'Assets'; A.mkdir(exist_ok=True)
S=2; W,H=1536,1024; rng=np.random.default_rng(90); r=random.Random(90)
FONTS=Path(os.environ.get('CASSETTE_FONT_DIR','/usr/share/fonts/opentype/urw-base35'))
NARROW=Path(os.environ.get('CASSETTE_NARROW_FONT','/usr/share/fonts/truetype/paratype/PTN77F.ttf'))
def f(name,size): return ImageFont.truetype(str(FONTS/name),round(size*S))
def xy(v):return tuple(round(i*S) for i in v)
def blank(w=W,h=H):return Image.new('RGBA',(round(w*S),round(h*S)))
def draw(im):return ImageDraw.Draw(im)
def rect(d,b,fill,rad=0,outline=None,width=1):
    if rad:d.rounded_rectangle(xy(b),radius=round(rad*S),fill=fill,outline=outline,width=max(1,round(width*S)))
    else:d.rectangle(xy(b),fill=fill,outline=outline,width=max(1,round(width*S)))
def ell(d,b,fill,outline=None,width=1):d.ellipse(xy(b),fill=fill,outline=outline,width=max(1,round(width*S)))
def line(d,pts,fill,width=1):d.line([xy(p) for p in pts],fill=fill,width=max(1,round(width*S)),joint='curve')
def poly(d,pts,fill):d.polygon([xy(p) for p in pts],fill=fill)
def noise(w,h,scale):
    return np.asarray(Image.fromarray(rng.integers(0,256,(max(2,h//scale),max(2,w//scale)),dtype=np.uint8)).resize((w,h),Image.Resampling.BICUBIC),dtype=np.float32)/127.5-1

def texture(w,h,base,kind):
    w,h=w*S,h*S; yy,xx=np.ogrid[:h,:w]; z=rng.normal(0,1,(h,w)).astype(np.float32)
    if kind=='paper': v=7*z+8*noise(w,h,5)+6*noise(w,h,27)+8*noise(w,h,160)+6*noise(w,h,400); v+=4*(1-yy/h)
    elif kind=='plastic':v=9*z+11*noise(w,h,6)+7*noise(w,h,90)+4*np.cos(xx*1.25)+3*np.cos(yy*1.65)+8*(1-yy/h)
    elif kind=='ivory':v=4*z+8*noise(w,h,8)+5*noise(w,h,55)+10*(1-yy/h)
    else:v=4*z+5*noise(w,h,4)+9*noise(w,h,70)
    arr=np.empty((h,w,4),np.uint8)
    for i,c in enumerate(base):arr[:,:,i]=np.clip(c+v,0,255).astype('uint8')
    arr[:,:,3]=255;return Image.fromarray(arr,'RGBA')
def maskshape(w,h,fn):m=Image.new('L',(w*S,h*S));fn(ImageDraw.Draw(m));return m
def mask_texture(im,mask):im.putalpha(mask);return im
def save(im,name):im.save(A/(name+'.png'),compress_level=6);return im
def shadow(mask,blur,dx,dy,opacity):
    a=Image.new('L',mask.size);a.paste(mask,(int(dx*S),int(dy*S)));a=a.filter(ImageFilter.GaussianBlur(blur*S)).point(lambda p:int(p*opacity));im=Image.new('RGBA',mask.size,(18,10,5,0));im.putalpha(a);return im
# 1. Molded shell, separately textured.
shell=blank();d=draw(shell);rect(d,(4,4,1532,1020),(15,12,10,255),64);rect(d,(10,10,1526,1011),(103,86,67,255),54);rect(d,(17,19,1519,1004),(34,29,25,255),49)
m=maskshape(W,H,lambda d:rect(d,(23,25,1513,998),255,44));shell.alpha_composite(mask_texture(texture(W,H,(52,43,35),'plastic'),m));d=draw(shell)
rect(d,(26,27,1510,997),None,44,(155,128,100,170),2);rect(d,(33,35,1503,991),None,40,(17,12,9,180),2)
# edge scuffs, never source-derived
for _ in range(1200):
    x=r.uniform(22,1514);y=r.choice([r.uniform(18,73),r.uniform(788,1001)])
    line(d,[(x,y),(x+r.uniform(1,13),y+r.uniform(-1.5,2))],(160,131,99,r.randint(18,100)),r.uniform(.35,1.3))
save(shell,'shell')
# 2. Paper with ragged perimeter and shadow.
pts=[(49,121),(82,84),(112,76),(1408,76),(1430,82),(1494,148),(1495,737),(1485,759),(1462,780),(71,780),(48,760),(42,744),(43,144)]
# interpolate tiny irregularities
p=[]
for i,a in enumerate(pts):
    b=pts[(i+1)%len(pts)];n=max(1,int(math.dist(a,b)/9))
    for j in range(n):t=j/n;p.append((a[0]+(b[0]-a[0])*t+r.uniform(-1.5,1.5),a[1]+(b[1]-a[1])*t+r.uniform(-1.5,1.5)))
mask=maskshape(W,H,lambda d:poly(d,p,255));paper=shadow(mask,4,0,5,.85);paper.alpha_composite(mask_texture(texture(W,H,(226,201,165),'paper'),mask));
# edge stain + stains over surface
st=blank();d=draw(st)
for i in range(160):
    x=r.uniform(45,1490);y=r.uniform(78,780);rx=r.uniform(3,80);ry=r.uniform(2,27);ell(d,(x-rx,y-ry,x+rx,y+ry),(120,72,29,r.randint(5,25)))
st=st.filter(ImageFilter.GaussianBlur(7*S));st.putalpha(Image.fromarray(np.minimum(np.asarray(st.getchannel('A')),np.asarray(mask))));paper.alpha_composite(st)
d=draw(paper);line(d,p+[p[0]],(244,221,182,190),1.4)
# Fold line and folded corner
a=blank();d=draw(a)
line(d,[(46,267),(235,270),(482,268),(780,266),(1080,269),(1492,266)],(93,56,30,125),2.1)
line(d,[(46,270),(235,273),(482,271),(780,269),(1080,272),(1492,269)],(255,235,193,160),1.5)
poly(d,[(1428,80),(1494,148),(1464,149),(1444,124)],(113,77,43,180));poly(d,[(1431,80),(1491,143),(1465,137),(1449,111)],(246,219,176,255));line(d,[(1431,80),(1449,111),(1465,137)],(255,242,207,230),2)
poly(d,[(45,656),(96,677),(220,780),(70,780),(48,760)],(192,139,71,55));paper.alpha_composite(a)
save(paper,'paper')
# 3. Screen print: two bands, distressed ink.
ink=blank();d=draw(ink);rect(d,(44,374,1494,429),(179,67,43,205));rect(d,(44,452,1494,512),(44,113,116,205))
# text helper with exact bounds, distressed printed ink later

def textfit(layer,text,b,font,fill,stroke=0):
    x,y,x2,y2=b; box=font.getbbox(text,stroke_width=round(stroke*S));tmp=Image.new('RGBA',(box[2]-box[0]+8,box[3]-box[1]+8));ImageDraw.Draw(tmp).text((4-box[0],4-box[1]),text,font=font,fill=fill,stroke_width=round(stroke*S),stroke_fill=fill);tmp=tmp.crop(tmp.getbbox()).resize(xy((x2-x,y2-y)),Image.Resampling.LANCZOS);layer.alpha_composite(tmp,xy((x,y)))
def wear(layer,amount=.14):
    arr=np.array(layer);h,w=arr.shape[:2];v=rng.random((h,w));cloud=noise(w,h,7);alpha=arr[:,:,3].astype(float);alpha*=np.where(v<amount,np.clip(.18+cloud*.3,0,.7),1);alpha*=np.where(cloud<-.72,.37,1);arr[:,:,3]=alpha.astype('uint8');return Image.fromarray(arr)
save(wear(ink,.18),'stripes')
# 4. Printed title & markings independently.
labels=blank();d=draw(labels);black=(31,27,23,255)
for i in range(3):poly(d,[(121+i*13,145),(132+i*13,145),(109+i*13,184),(99+i*13,184)],(173,58,32,255))
textfit(labels,'D.A PRODUCTION',(184,145,434,183),ImageFont.truetype(str(NARROW),82*S),black)
line(d,[(471,114),(471,215)],black,1.5);line(d,[(1203,114),(1203,215)],black,1.5)
textfit(labels,'Cassette 90',(505,103,1129,259),f('Z003-MediumItalic.otf',155),black,1.9)
line(d,[(576,273),(654,269),(792,265),(967,260),(1080,263),(1128,267)],(181,59,39,240),7)
for j,t in enumerate(['C A S S E T T E','T A P E','E M U L A T I O N']):textfit(labels,t,(1254,128+j*28,1254+[136,68,153][j],142+j*28),f('NimbusSans-Regular.otf',20),black)
save(wear(labels,.08),'title_wordmark');labels=blank();d=draw(labels)
for cx,lab,l,rgt in [(246,'WARMTH','0','10'),(1291,'MIX','DRY','WET')]:
    for i in range(21):
        a=math.radians(-135+i*13.5);ra=120 if i%5==0 else 116;rb=132 if i%5==0 else 123
        line(d,[(cx+ra*math.sin(a),438-ra*math.cos(a)),(cx+rb*math.sin(a),438-rb*math.cos(a))],black,2.4 if i%5==0 else 1.5)
    textfit(labels,l,(cx-116-(20 if lab=='MIX' else 0),540,cx-102+(20 if lab=='MIX' else 0),559),f('NimbusSans-Bold.otf',26),black)
    textfit(labels,rgt,(cx+96,540,cx+123+(13 if lab=='MIX' else 0),559),f('NimbusSans-Bold.otf',26),black)
    width=156 if lab=='WARMTH' else 62;textfit(labels,lab,(cx-width/2,577,cx+width/2,603),f('NimbusSans-Bold.otf',36),black)
textfit(labels,'WEAR',(352,650,475,681),f('NimbusSans-Bold.otf',43),black)
for i in range(11):x=527+i*58.6;line(d,[(x,696),(x,715 if i%5==0 else 719)],black,1.8)
textfit(labels,'0',(520,724,534,744),f('NimbusSans-Regular.otf',25),black);textfit(labels,'10',(1100,724,1127,744),f('NimbusSans-Regular.otf',25),black)
textfit(labels,'Mixtape',(1207,640,1468,736),f('Z003-MediumItalic.otf',100),(38,72,118,255),.3);line(d,[(1227,751),(1437,694)],(38,72,118,230),2)
save(wear(labels,.06),'control_print')
# 5. Bottom molded cassette details, hardware independently.
base=blank();d=draw(base)
poly(d,[(271,796),(1254,796),(1318,995),(209,995)],(19,15,12,255));poly(d,[(278,803),(1247,803),(1303,989),(224,989)],(102,83,64,255));poly(d,[(284,811),(1242,811),(1293,983),(236,983)],(46,37,29,255))
bm=maskshape(W,H,lambda d:poly(d,[(289,816),(1237,816),(1287,977),(243,977)],255));base.alpha_composite(mask_texture(texture(W,H,(46,38,31),'plastic'),bm));d=draw(base)
for i in range(3):line(d,[(285+i*2,814+i*2),(1242-i*2,814+i*2)],(150-i*28,122-i*22,94-i*15,200),1)
for x,y,rad in [(392,937,39),(1140,937,39)]:ell(d,(x-rad-3,y-rad-3,x+rad+3,y+rad+3),(113,93,70,255));ell(d,(x-rad,y-rad,x+rad,y+rad),(12,10,8,255));ell(d,(x-rad+3,y-rad+3,x+rad-3,y+rad-3),(20,16,12,255))
for b in [(510,887,567,945),(968,887,1025,945),(705,873,833,931)]:rect(d,b,(115,92,67,255),17);rect(d,(b[0]+2,b[1]+2,b[2]-2,b[3]-2),(18,14,10,255),15);rect(d,(b[0]+6,b[1]+6,b[2]-6,b[3]-6),(39,30,23,255),12)
save(base,'bottom_molding')
# screw masters (local, reusable)
screw=blank(74,74);d=draw(screw)
for i in range(30,0,-1):
    c=int(43+95*(1-i/31));ell(d,(37-i,37-i,37+i,37+i),(c+12,c+3,c-7,255))
ell(d,(9,9,65,65),None,(170,140,109,255),2);ell(d,(14,14,60,60),None,(38,27,19,255),2)
poly(d,[(32,19),(43,19),(43,31),(55,31),(55,42),(43,42),(43,55),(32,55),(32,42),(20,42),(20,31),(32,31)],(22,16,11,255));line(d,[(20,42),(32,42),(32,55),(43,55)],(155,126,97,255),1.5)
save(screw,'screw')
# 6. Window bezel/backplate, tape rolls independent from reels.
window=blank(700,278);d=draw(window);rect(d,(1,1,699,277),(83,52,29,110),49);rect(d,(5,4,695,274),(248,224,184,255),45);rect(d,(8,6,692,270),(27,22,18,255),43);rect(d,(13,12,687,264),(88,72,55,255),39);rect(d,(18,17,682,259),(30,24,19,255),34);rect(d,(24,23,676,253),(17,14,12,255),28)
maskw=maskshape(700,278,lambda d:rect(d,(24,23,676,253),255,28));window.alpha_composite(mask_texture(texture(700,278,(43,34,27),'dark'),maskw));d=draw(window);rect(d,(18,17,682,259),None,34,(125,106,82,255),1.5);rect(d,(24,23,676,253),None,28,(14,10,7,255),2)
save(window,'window_bezel')
tape=blank(650,230);d=draw(tape)
for cx,rad in [(138,191),(510,170)]:
    for rr in range(rad,2,-1):
        val=37+int(9*math.sin(rr*1.7)+5*math.sin(rr*.22));ell(d,(cx-rr,115-rr,cx+rr,115+rr),(val+10,val+1,val-5,255))
# tape band across the center
rect(d,(139,94,511,128),(48,34,25,255));line(d,[(139,95),(511,95)],(117,90,68,170),1.6);line(d,[(139,127),(511,127)],(22,15,10,255),2)
tape.putalpha(maskshape(650,230,lambda d:rect(d,(1,1,649,229),255,27)));save(tape,'tape_windings')
# reel local master, all rotate with tape activity
reel=blank(210,210);d=draw(reel)
for rr in range(104,0,-1):
    if rr>98:c=(130,104,75,255)
    elif rr>91:c=(205,176,135,255)
    elif rr>79:c=(228,202,163,255)
    elif rr>72:c=(162,131,95,255)
    elif rr>62:c=(213,185,146,255)
    elif rr>55:c=(133,106,74,255)
    else:c=(35,28,21,255)
    ell(d,(105-rr,105-rr,105+rr,105+rr),c)
for i in range(8):
    a=i*math.tau/8;pts=[(105+rr*math.cos(a+off),105+rr*math.sin(a+off)) for rr,off in [(78,-.20),(91,-.20),(91,.20),(78,.20)]];poly(d,pts,(153,127,93,255));line(d,[pts[0],pts[1],pts[2]],(111,85,58,255),1)
for i in range(6):
    a=i*math.tau/6;pts=[(105+rr*math.cos(a+off),105+rr*math.sin(a+off)) for rr,off in [(48,-.17),(62,-.17),(62,.17),(48,.17)]];poly(d,pts,(211,181,141,255))
# center is transparent where hub is open, but leave teeth
ar=np.array(reel);yy,xx=np.ogrid[:420,:420];rr=np.hypot(xx-210,yy-210)/2;ang=np.arctan2(yy-210,xx-210);hole=(rr<48)|((rr<55)&(np.abs(np.cos(ang*3))<.87));ar[hole,3]=0;reel=Image.fromarray(ar);
# Directional bevel shading and fine polymer grain.
ar=np.array(reel);yy,xx=np.ogrid[:420,:420];rr=np.hypot(xx-210,yy-210)/2;angle=np.arctan2(yy-210,xx-210);lighting=(-np.sin(angle)*18-np.cos(angle)*8)*np.minimum(1,rr/60);lighting+=5*np.sin(rr*.49)+rng.normal(0,2,(420,420));ar[:,:,:3]=np.clip(ar[:,:,:3].astype(float)+lighting[:,:,None],0,255).astype('uint8');reel=Image.fromarray(ar);save(reel,'reel')
# window glass: gradients and scratches clipped to recessed interior
glass=blank(650,230);d=draw(glass)
for j in range(230):
    a=int(14+32*math.exp(-j/18)+22*math.exp(-(j-105)**2/25)+18*math.exp(-(j-220)**2/60));line(d,[(0,j),(650,j)],(211,188,153,a),1)
for _ in range(110):
    x=r.uniform(0,650);y=r.uniform(0,230);line(d,[(x,y),(x+r.uniform(-22,25),y+r.uniform(-12,10))],(225,200,163,r.randint(8,50)),r.uniform(.35,.8))
ma=maskshape(650,230,lambda d:rect(d,(1,1,649,229),255,27));glass.putalpha(Image.fromarray(np.minimum(np.asarray(glass.getchannel('A')),np.asarray(ma))));save(glass,'glass')
knobshadow=blank(260,260);m=maskshape(260,260,lambda d:ell(d,(25,26,235,236),255));knobshadow.alpha_composite(shadow(m,7,0,9,.85));save(knobshadow,'knob_shadow')
knob=blank(230,230);d=draw(knob)
for rr in range(113,0,-1):
    c=(29,22,15,255) if rr>109 else (102,78,50,255) if rr>103 else (177,146,105,255) if rr>94 else (221,196,156,255)
    ell(d,(115-rr,115-rr,115+rr,115+rr),c)
for i in range(76):
    a=i*math.tau/76;pts=[(115+rr*math.cos(a+off),115+rr*math.sin(a+off)) for rr,off in [(99,-.021),(109,-.022),(109,.022),(99,.021)]];c=165+int(35*math.sin(-a));poly(d,pts,(c+15,c,c-25,255));line(d,[pts[0],pts[1]],(92,67,40,255),.8)
km=maskshape(230,230,lambda d:ell(d,(20,20,210,210),255));knob.alpha_composite(mask_texture(texture(230,230,(225,201,163),'ivory'),km));d=draw(knob);ell(d,(19,19,211,211),None,(249,229,191,255),2);ell(d,(21,21,209,209),None,(163,128,86,190),1)
for _ in range(120):
    x=r.uniform(25,205);y=r.uniform(25,205)
    if math.hypot(x-115,y-115)<89:line(d,[(x,y),(x+r.uniform(1,4),y+r.uniform(-1,2))],(116,84,48,r.randint(20,65)),.5)

ar=np.array(knob);yy,xx=np.ogrid[:460,:460];rr=np.hypot(xx-230,yy-230)/2;angle=np.arctan2(yy-230,xx-230);lighting=(-np.sin(angle)*20-np.cos(angle)*8)*np.minimum(1,rr/90);lighting+=np.where(rr>95,-9,4)+rng.normal(0,1.8,(460,460));ar[:,:,:3]=np.clip(ar[:,:,:3].astype(float)+lighting[:,:,None],0,255).astype('uint8');knob=Image.fromarray(ar);save(knob,'knob_body')
pointer=blank(230,230);d=draw(pointer);rect(d,(109,20,121,96),(55,44,33,255),2);rect(d,(110,21,120,95),(20,18,16,255),1);line(d,[(120,24),(120,92)],(112,91,67,255),.75);save(pointer,'knob_pointer')
track=blank(626,54);d=draw(track);rect(d,(1,1,625,53),(161,119,76,145),23);rect(d,(4,4,622,50),(244,221,182,255),20);rect(d,(8,8,618,46),(83,58,35,255),17);rect(d,(10,10,616,44),(22,18,14,255),15);rect(d,(13,15,613,40),(38,29,20,255),11);line(d,[(26,40),(600,40)],(120,90,54,170),2);save(track,'slider_track')
thumb=blank(110,100);m=maskshape(110,100,lambda d:rect(d,(9,5,101,83),255,15));thumb.alpha_composite(shadow(m,5,0,7,.85));d=draw(thumb);rect(d,(9,5,101,83),(106,76,45,255),15);rect(d,(11,6,99,79),(241,218,178,255),14);tm=maskshape(110,100,lambda d:rect(d,(14,9,96,75),255,12));thumb.alpha_composite(mask_texture(texture(110,100,(225,198,154),'ivory'),tm));d=draw(thumb)
for x in range(27,86,11):rect(d,(x,15,x+5,67),(147,109,66,255),2);line(d,[(x+5,17),(x+5,66)],(249,230,193,255),1)
save(thumb,'slider_thumb')
fixed=blank()
for name in ['shell','paper','stripes','title_wordmark','control_print','bottom_molding']:fixed.alpha_composite(Image.open(A/(name+'.png')))
for x,y in [(18,24),(1444,24),(18,909),(1444,909)]:fixed.alpha_composite(screw,xy((x,y)))
fixed.alpha_composite(window,xy((421,309)));fixed.alpha_composite(tape,xy((446,333)));fixed.alpha_composite(knobshadow,xy((116,308)));fixed.alpha_composite(knobshadow,xy((1161,308)));fixed.alpha_composite(track,xy((505,639)));save(fixed,'panel_fixed')
preview=fixed.copy()
for x,y,a in [(454,343,15),(874,343,35)]:preview.alpha_composite(reel.rotate(-a,Image.Resampling.BICUBIC),xy((x,y)))
preview.alpha_composite(glass,xy((446,333)))
for cx,v in [(246,.35),(1291,.70)]:
    a=-135+270*v;preview.alpha_composite(knob,xy((cx-115,323)));preview.alpha_composite(pointer.rotate(-a,Image.Resampling.BICUBIC),xy((cx-115,323)))
preview.alpha_composite(thumb,xy((527+586*.25-55,621)))
preview.convert('RGB').resize((1536,1024),Image.Resampling.LANCZOS).save(ROOT/'Preview'/'assembled.png')
manifest={p.name:{'dimensions':list(Image.open(p).size),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(A.glob('*.png'))};(ROOT/'Docs'/'asset-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
