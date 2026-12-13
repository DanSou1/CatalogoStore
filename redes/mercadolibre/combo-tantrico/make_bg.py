import numpy as np, cv2, math, random
import cairocffi as cairo
W,H=1240,2200   # larger than frame for slow drift
rng=np.random.default_rng(3)
y,x=np.mgrid[0:H,0:W].astype(np.float32)
# satin folds: sum of smooth waves -> height field
h=np.zeros((H,W),np.float32)
for i in range(6):
    a=rng.uniform(0.3,1.2); f=rng.uniform(0.0012,0.003); ph=rng.uniform(0,6.28); amp=rng.uniform(0.5,1.0)
    u=x*np.cos(a)+y*np.sin(a)
    h+=amp*np.sin(u*f*2*np.pi+ph+0.6*np.sin(y*0.0015+i))
h=cv2.GaussianBlur(h,(0,0),10)*18
gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=5); gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=5)
n=np.dstack([-gx,-gy,np.full_like(h,40)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
Ld=np.array([-0.35,-0.55,0.76]); Ld/=np.linalg.norm(Ld)
diff=np.clip((n*Ld).sum(2),0,1)
Hv=Ld+np.array([0,0,1]); Hv/=np.linalg.norm(Hv)
spec=np.clip((n*Hv).sum(2),0,1)**18
# base wine/plum
base=np.array([16,4,38],np.float32)   # BGR deep wine-plum
lit=np.array([52,16,118],np.float32)
img=base+(lit-base)*diff[...,None]+np.array([150,120,235],np.float32)*spec[...,None]*0.22
# spotlight + vignette
cx,cy=W*0.5,H*0.42
r=np.sqrt(((x-cx)/(W*0.75))**2+((y-cy)/(H*0.6))**2)
img*= (1.15-0.75*np.clip(r,0,1.2)**1.6)[...,None]
img=np.clip(img,0,255)
# warm glow corners (candles)
for (gx_,gy_,rad,col) in [(80,140,520,(40,90,255)),(1180,2050,600,(60,80,230)),(1200,300,380,(120,60,240))]:
    g=np.exp(-((x-gx_)**2+(y-gy_)**2)/(2*rad**2))[...,None]
    img=img+np.array(col,np.float32)*g*0.10
img=np.clip(img,0,255).astype(np.uint8)
# petals with depth blur + gold confetti
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
rnd=random.Random(11)
def petal(cx,cy,s,a,col,alpha=1):
    c.save(); c.translate(cx,cy); c.rotate(a)
    c.move_to(0,-s); c.curve_to(s*0.95,-s*0.75,s*0.85,s*0.7,0,s*0.6); c.curve_to(-s*0.85,s*0.7,-s*0.95,-s*0.75,0,-s)
    g=cairo.RadialGradient(-s*0.25,-s*0.35,s*0.05,0,0,s*1.15)
    g.add_color_stop_rgba(0,min(1,col[0]*1.35),col[1]*1.2,col[2]*1.2,alpha)
    g.add_color_stop_rgba(0.7,col[0],col[1],col[2],alpha)
    g.add_color_stop_rgba(1,col[0]*0.45,col[1]*0.3,col[2]*0.35,alpha)
    c.set_source(g); c.fill(); c.restore()
pts=[]
while len(pts)<22:
    px,py=rnd.uniform(0,W),rnd.uniform(0,H)
    if 0.18*W<px<0.82*W and 0.15*H<py<0.72*H: continue
    pts.append((px,py))
layer_sharp=[];
for px,py in pts:
    petal(px,py,rnd.uniform(40,70),rnd.uniform(0,6.3),rnd.choice([(0.62,0.04,0.12),(0.55,0.02,0.1),(0.72,0.08,0.18)]))
pet=np.frombuffer(surf.get_data(),np.uint8).reshape(H,W,4).copy()
# shadow under petals
sh=cv2.GaussianBlur(pet[...,3],(0,0),7); sh=np.roll(np.roll(sh,10,0),6,1).astype(np.float32)/255*0.55
img=(img.astype(np.float32)*(1-sh[...,None])).astype(np.uint8)
a=pet[...,3:4].astype(np.float32)/255
img=(img.astype(np.float32)*(1-a)+pet[...,:3].astype(np.float32)).clip(0,255).astype(np.uint8)
# out of focus foreground petals (big, blurred) at corners
surf2=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf2)
for px,py,s in [(60,620,150),(1190,1500,170),(130,1950,140),(1150,80,120)]:
    petal(px,py,s,rnd.uniform(0,6.3),(0.6,0.05,0.14),0.95)
p2=np.frombuffer(surf2.get_data(),np.uint8).reshape(H,W,4).copy()
p2=cv2.GaussianBlur(p2,(0,0),18)
a=p2[...,3:4].astype(np.float32)/255
img=(img.astype(np.float32)*(1-a)+p2[...,:3].astype(np.float32)).clip(0,255).astype(np.uint8)
# fine grain
img=np.clip(img.astype(np.int16)+rng.normal(0,3,img.shape[:2])[...,None].astype(np.int16),0,255).astype(np.uint8)
cv2.imwrite('/home/claude/w/bg_satin.png',img)
cv2.imwrite('/home/claude/w/bg_prev.jpg',cv2.resize(img,(310,550)))
