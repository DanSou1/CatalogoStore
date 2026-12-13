"""Cambia la sábana por satín vino con pétalos y arma la línea de tiempo (solo video)."""
import cv2, numpy as np, subprocess, sys, math, random
sys.path.insert(0,'/home/claude/w/scripts')
from recolor import weight, LUT
import cairocffi as cairo
SRC='/home/claude/w/src.mp4'; OUT=sys.argv[1] if len(sys.argv)>1 else '/home/claude/w/bgv.mp4'
ONLY=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
FPS=30
SEGS=[(0.9,4.3,1.0),(8.8,22.4,1.12),(23.7,28.6,1.0)]
# crop (full-res coords) then scale to 1080x1920
CX,CY,CW,CH=40,0,1000,1778
P={'lychee':([(176,1034),(486,1194),(400,1424),(84,1260)],9.2),
   'perfume':([(645,314),(785,194),(986,446),(830,560)],11.5),
   'baraja':([(620,1156),(916,1142),(926,1420),(632,1434)],13.9),
   'heart':([(110,520),(150,468),(200,466),(237,480),(292,550),(299,612),(256,662),(170,667),(108,632),(93,570)],19.0),
   'box':([(394,560),(902,560),(904,1066),(394,1066)],9.4)}
def poly_mask(shape,pts,dx,dy,grow=-3):
    m=np.zeros(shape,np.uint8)
    p=np.array(pts,np.float32); c=p.mean(0); p=c+(p-c)*(1+grow/np.linalg.norm(p-c,axis=1).mean())
    cv2.fillPoly(m,[np.round(p+[dx,dy]).astype(np.int32)],255,cv2.LINE_AA); return m
def heart_mask(shape,dx,dy):
    m=np.zeros(shape,np.uint8); cv2.ellipse(m,(205+dx,594+dy),(112,128),0,0,360,255,-1,cv2.LINE_AA); return m
def petals(W,H,seed=7):
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
    rnd=random.Random(seed)
    spots=[]
    # edges & corners, keep the central product column mostly clear
    while len(spots)<18:
        x=rnd.uniform(-20,W+20); y=rnd.uniform(-20,H+20)
        if 0.22*W<x<0.80*W and 0.18*H<y<0.70*H: continue
        if y>0.86*H and x>0.55*W: continue
        spots.append((x,y))
    for x,y in spots:
        s=rnd.uniform(44,72); a=rnd.uniform(0,2*math.pi)
        c.save(); c.translate(x,y); c.rotate(a)
        # soft shadow
        c.save(); c.translate(6,9)
        c.move_to(0,-s); c.curve_to(s*0.95,-s*0.7,s*0.8,s*0.75,0,s*0.55); c.curve_to(-s*0.8,s*0.75,-s*0.95,-s*0.7,0,-s)
        c.set_source_rgba(0,0,0,0.28); c.fill(); c.restore()
        c.move_to(0,-s); c.curve_to(s*0.95,-s*0.7,s*0.8,s*0.75,0,s*0.55); c.curve_to(-s*0.8,s*0.75,-s*0.95,-s*0.7,0,-s)
        g=cairo.RadialGradient(-s*0.2,-s*0.3,s*0.1,0,0,s*1.1)
        hue=rnd.choice([(0.55,0.03,0.10),(0.48,0.02,0.08),(0.62,0.06,0.14)])
        g.add_color_stop_rgba(0,hue[0]+0.12,hue[1]+0.05,hue[2]+0.06,1)
        g.add_color_stop_rgba(1,hue[0]*0.55,hue[1]*0.4,hue[2]*0.5,1)
        c.set_source(g); c.fill_preserve()
        c.set_source_rgba(1,0.85,0.9,0.18); c.set_line_width(1.5); c.stroke()
        # vein
        c.move_to(0,-s*0.7); c.curve_to(s*0.08,-s*0.2,-s*0.05,s*0.1,0,s*0.4); c.set_source_rgba(0.3,0,0.05,0.25); c.set_line_width(2); c.stroke()
        c.restore()
    buf=np.frombuffer(surf.get_data(),np.uint8).reshape(H,W,4).copy()
    return buf  # BGRA premultiplied
def main():
    cap=cv2.VideoCapture(SRC); sfps=cap.get(5)
    frames={}  # we need src times list
    times=[]
    for a,b,sp in SEGS:
        n=int(round((b-a)/sp*FPS))
        times+= [a+i/FPS*sp for i in range(n)]
    if ONLY: times=ONLY
    want=sorted(set(int(round(t*sfps)) for t in times))
    idx=0; need=set(want); store={}
    while need:
        ok,f=cap.read()
        if not ok: break
        if idx in need: store[idx]=f; need.discard(idx)
        idx+=1
    f1=store.get(int(round(1.0*sfps)))
    if f1 is None:
        cap2=cv2.VideoCapture(SRC); cap2.set(1,int(round(1.0*sfps))); _,f1=cap2.read()
    H,W=f1.shape[:2]
    g1=cv2.cvtColor(cv2.resize(f1,(W//2,H//2)),cv2.COLOR_BGR2GRAY)
    tmpl={}
    for k,(pts,_) in P.items():
        if pts is None: x0,y0,x1,y1=93,466,317,722
        else:
            p=np.array(pts); x0,y0=p.min(0); x1,y1=p.max(0)
        tmpl[k]=(g1[y0//2:y1//2,x0//2:x1//2].copy(),x0//2,y0//2)
    cap3=cv2.VideoCapture(SRC); cap3.set(1,int(round(25.0*sfps))); _,f25=cap3.read()
    LID=[(223,562),(760,545),(785,1075),(257,1110)]
    lp=np.array(LID); lx0,ly0=lp.min(0)//2; lx1,ly1=lp.max(0)//2
    g25=cv2.cvtColor(cv2.resize(f25,(W//2,H//2)),cv2.COLOR_BGR2GRAY)
    ltp=g25[ly0+20:ly1-20,lx0+20:lx1-20]; lastd=[0,0]
    pet=petals(W,H)
    pa=pet[...,3:4].astype(np.float32)/255; prgb=pet[...,:3].astype(np.float32)
    # reference lighting of the sheet
    L1=cv2.cvtColor(f1,cv2.COLOR_BGR2LAB)[...,0]
    wb=weight(f1); Lref=cv2.inpaint(L1,(wb<128).astype(np.uint8)*255,5,cv2.INPAINT_TELEA)
    Lref=cv2.GaussianBlur(Lref.astype(np.float32),(0,0),40)
    ow,oh=1080,1920
    if ONLY: outs=[]
    else:
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{ow}x{oh}','-r',str(FPS),'-i','-',
            '-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
    for t in times:
        f=store[int(round(t*sfps))]
        w=weight(f).astype(np.float32)/255  # 1 = background
        g=cv2.cvtColor(cv2.resize(f,(W//2,H//2)),cv2.COLOR_BGR2GRAY)
        prot=np.zeros((H,W),np.uint8)
        for k,(pts,tend) in P.items():
            if t>tend: continue
            tp,x0,y0=tmpl[k]; th,tw=tp.shape
            sx0,sy0=max(0,x0-64),max(0,y0-64); sx1,sy1=min(W//2,x0+tw+64),min(H//2,y0+th+64)
            r=cv2.matchTemplate(g[sy0:sy1,sx0:sx1],tp,cv2.TM_CCOEFF_NORMED)
            _,sc,_,loc=cv2.minMaxLoc(r)
            if sc<0.6: continue
            dx=(sx0+loc[0]-x0)*2; dy=(sy0+loc[1]-y0)*2
            m=heart_mask((H,W),dx,dy) if pts is None else poly_mask((H,W),pts,dx,dy)
            prot=np.maximum(prot,m)
        if t>=23.6:
            th,tw=ltp.shape; m0=110
            sx0,sy0=max(0,lx0+20-m0),max(0,ly0+20-m0); sx1,sy1=min(W//2,lx0+20+tw+m0),min(H//2,ly0+20+th+m0)
            r=cv2.matchTemplate(g[sy0:sy1,sx0:sx1],ltp,cv2.TM_CCOEFF_NORMED); _,sc,_,loc=cv2.minMaxLoc(r)
            if sc>0.35: lastd=[(sx0+loc[0]-lx0-20)*2,(sy0+loc[1]-ly0-20)*2]
            prot=np.maximum(prot,poly_mask((H,W),LID,lastd[0],lastd[1],-2))
        prot=cv2.GaussianBlur(prot,(0,0),2).astype(np.float32)/255
        a=np.minimum(w,1-prot)[...,None]
        lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB); L=lab[...,0]
        col=cv2.merge([cv2.LUT(L,LUT[:,i].copy()) for i in range(3)]).astype(np.float32)
        shade=np.clip(L.astype(np.float32)/np.maximum(Lref,1),0.25,1.2)[...,None]
        col=col*(1-pa)+prgb*shade*1.0+col*0*pa
        out=f.astype(np.float32)*(1-a)+col*a
        out=np.clip(out,0,255).astype(np.uint8)
        out=cv2.resize(out[CY:CY+CH,CX:CX+CW],(ow,oh),interpolation=cv2.INTER_CUBIC)
        if ONLY: outs.append(out)
        else: ff.stdin.write(out.tobytes())
    if ONLY:
        cv2.imwrite('/home/claude/w/proc_test.jpg',np.hstack([cv2.resize(o,(360,640)) for o in outs]))
    else:
        ff.stdin.close(); ff.wait()
    print('frames',len(times))
main()
