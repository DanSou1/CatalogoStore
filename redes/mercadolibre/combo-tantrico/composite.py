"""Fondo nuevo (satín) con máscaras SAM2 + efectos (zoom, destellos, flashes). Salida: video sin audio."""
import cv2, numpy as np, subprocess, sys, math, random
W='/home/claude/w'
OUT=sys.argv[1]; ONLY=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
times=[float(x) for x in open(W+'/times.txt')]
N=len(times); FPS=30
M=np.load(W+'/masks_obj.npy',mmap_mode='r').max(axis=1)
BG=cv2.imread(W+'/bg_satin.png')
END=cv2.imread(W+'/end_ml_combo_tantrico.png')
CX,CY,CW,CH=40,0,1000,1778
EVENTS=[4.47,6.5,8.55,11.2,14.0]      # item into box -> punch
LID=15.84; GIFT=18.05; TADA=19.2; CUTS=[3.4,15.54]
END_T=N/FPS; END_D=4.5
rnd=random.Random(5)
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def zoom_at(t):
    z=1.0
    if t<0.9: z+=0.14*(1-ease(t/0.9))
    for e in EVENTS+[LID]:
        if e<=t<e+0.6: z+=0.05*math.sin(math.pi*(t-e)/0.6)
    return z
def sparkle_layer(h,w,t,origin,t0,count=26,spread=420,seed=0):
    lay=np.zeros((h//2,w//2,3),np.float32)
    r=random.Random(seed)
    for i in range(count):
        st=t0+r.uniform(0,0.5); life=r.uniform(0.6,1.2)
        p=(t-st)/life
        if not 0<=p<=1: continue
        ang=r.uniform(0,6.28); dist=r.uniform(0.2,1)*spread*ease(p)
        x=(origin[0]+math.cos(ang)*dist)/2; y=(origin[1]+math.sin(ang)*dist-60*p)/2
        s=r.uniform(6,16)*(1-p)*(0.6+0.4*math.sin(p*20+i))
        col=r.choice([(160,220,255),(200,150,255),(255,255,255),(120,200,255)])
        cv2.line(lay,(int(x-s),int(y)),(int(x+s),int(y)),col,1,cv2.LINE_AA)
        cv2.line(lay,(int(x),int(y-s)),(int(x),int(y+s)),col,1,cv2.LINE_AA)
        cv2.circle(lay,(int(x),int(y)),max(1,int(s/4)),col,-1,cv2.LINE_AA)
    glow=cv2.GaussianBlur(lay,(0,0),4)
    lay=lay+glow*1.5
    return cv2.resize(lay,(w,h))
def leak(h,w,t,t0,d=0.8):
    p=(t-t0)/d
    if not 0<=p<=1: return None
    x=-300+p*(w+600)
    yy,xx=np.mgrid[0:h:8,0:w:8].astype(np.float32)
    g=np.exp(-((xx-x)**2/(2*260**2)+(yy-h*0.4)**2/(2*900**2)))*math.sin(math.pi*p)
    g=cv2.resize(g,(w,h))[...,None]
    return g*np.array([80,140,255],np.float32)*0.55
def grade(f):
    # warm, slightly more contrast on the real footage
    lut=np.clip((np.arange(256)-128)*1.08+128+4,0,255).astype(np.uint8)
    f=cv2.LUT(f,lut)
    b,g,r=cv2.split(f)
    r=cv2.add(r,8); b=cv2.subtract(b,6)
    return cv2.merge([b,g,r])
def mask_for(k,frames_small):
    j=k//2
    if k%2==0 or j+1>=len(M): return M[min(j,len(M)-1)].astype(np.float32)/255
    a=M[j].astype(np.float32)/255; b=M[j+1].astype(np.float32)/255
    # warp neighbours halfway with flow
    g0=cv2.cvtColor(frames_small[0],cv2.COLOR_BGR2GRAY); g1=cv2.cvtColor(frames_small[1],cv2.COLOR_BGR2GRAY)
    fl=cv2.calcOpticalFlowFarneback(g0,g1,None,0.5,3,21,3,5,1.1,0)
    hh,ww=g0.shape; gx,gy=np.meshgrid(np.arange(ww),np.arange(hh))
    fl=cv2.resize(fl,(540,960))*2
    gx,gy=np.meshgrid(np.arange(540),np.arange(960))
    wa=cv2.remap(a,(gx-fl[...,0]*0.5).astype(np.float32),(gy-fl[...,1]*0.5).astype(np.float32),cv2.INTER_LINEAR)
    wb=cv2.remap(b,(gx+fl[...,0]*0.5).astype(np.float32),(gy+fl[...,1]*0.5).astype(np.float32),cv2.INTER_LINEAR)
    return np.maximum(wa,wb)*0.5+np.minimum(wa,wb)*0.5

P={'lychee':([(176,1034),(486,1194),(400,1424),(84,1260)],9.2),
   'perfume':([(645,314),(785,194),(986,446),(830,560)],11.5),
   'labial':([(336,330),(500,320),(516,470),(356,484)],16.1),
   'baraja':([(620,1156),(916,1142),(926,1420),(632,1434)],13.9),
   'heart':([(110,520),(150,468),(200,466),(237,480),(292,550),(299,612),(256,662),(170,667),(108,632),(93,570)],19.0),
   'box':([(394,560),(902,560),(904,1066),(394,1066)],9.4)}
LIDP=[(223,562),(760,545),(785,1075),(257,1110)]
def poly_mask(shape,pts,dx,dy,grow=-3):
    m=np.zeros(shape,np.uint8)
    p=np.array(pts,np.float32); c=p.mean(0); p=c+(p-c)*(1+grow/np.linalg.norm(p-c,axis=1).mean())
    cv2.fillPoly(m,[np.round(p+[dx,dy]).astype(np.int32)],255,cv2.LINE_AA); return m
class Tracker:
    def __init__(s,f1,f25):
        H,Wd=f1.shape[:2]; s.H,s.W=H,Wd
        g1=cv2.cvtColor(cv2.resize(f1,(Wd//2,H//2)),cv2.COLOR_BGR2GRAY); s.t={}
        for k,(pts,_) in P.items():
            p=np.array(pts); x0,y0=p.min(0); x1,y1=p.max(0)
            s.t[k]=(g1[y0//2:y1//2,x0//2:x1//2].copy(),x0//2,y0//2)
        lp=np.array(LIDP); s.lx0,s.ly0=lp.min(0)//2; lx1,ly1=lp.max(0)//2
        g25=cv2.cvtColor(cv2.resize(f25,(Wd//2,H//2)),cv2.COLOR_BGR2GRAY)
        s.ltp=g25[s.ly0+20:ly1-20,s.lx0+20:lx1-20]; s.lastd=[0,0]
    def prot(s,f,t):
        H,Wd=s.H,s.W; g=cv2.cvtColor(cv2.resize(f,(Wd//2,H//2)),cv2.COLOR_BGR2GRAY)
        pr=np.zeros((H,Wd),np.uint8)
        for k,(pts,tend) in P.items():
            if t>tend: continue
            tp,x0,y0=s.t[k]; th,tw=tp.shape
            sx0,sy0=max(0,x0-90),max(0,y0-90); sx1,sy1=min(Wd//2,x0+tw+90),min(H//2,y0+th+90)
            best=(-1,None,1.0)
            for scl in (1.0,1.07,1.14):
                tps=cv2.resize(tp,None,fx=scl,fy=scl) if scl!=1.0 else tp
                if tps.shape[0]>=sy1-sy0 or tps.shape[1]>=sx1-sx0: continue
                r=cv2.matchTemplate(g[sy0:sy1,sx0:sx1],tps,cv2.TM_CCOEFF_NORMED); _,sc,_,loc=cv2.minMaxLoc(r)
                if sc>best[0]: best=(sc,loc,scl)
            sc,loc,scl=best
            if sc<0.45: continue
            pp=np.array(pts,np.float32); org=np.array([x0*2,y0*2],np.float32)
            pp=org+(pp-org)*scl
            pm=poly_mask((H,Wd),pp,(sx0+loc[0]-x0)*2,(sy0+loc[1]-y0)*2,-8 if k=='baraja' else -3)
            if k=='labial':
                lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32); c=np.hypot(lab[...,1]-128,lab[...,2]-128)
                sheet=((c<10)&(lab[...,0]>95)).astype(np.uint8)
                sheet=cv2.morphologyEx(sheet,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
                pm=(pm*(1-sheet)).astype(np.uint8)
            pr=np.maximum(pr,pm)
        if t>=23.6:
            th,tw=s.ltp.shape; m0=110
            sx0,sy0=max(0,s.lx0+20-m0),max(0,s.ly0+20-m0); sx1,sy1=min(Wd//2,s.lx0+20+tw+m0),min(H//2,s.ly0+20+th+m0)
            r=cv2.matchTemplate(g[sy0:sy1,sx0:sx1],s.ltp,cv2.TM_CCOEFF_NORMED); _,sc,_,loc=cv2.minMaxLoc(r)
            if sc>0.35: s.lastd=[(sx0+loc[0]-s.lx0-20)*2,(sy0+loc[1]-s.ly0-20)*2]
            pr=np.maximum(pr,poly_mask((H,Wd),LIDP,s.lastd[0],s.lastd[1],-2))
        return pr.astype(np.float32)/255
def main():
    cap=cv2.VideoCapture(W+'/src.mp4'); sf=cap.get(5)
    idxs=[int(round(t*sf)) for t in times]
    want_k=ONLY if ONLY is not None else list(range(N))
    need=set()
    for k in want_k:
        if k<N: need|={idxs[k]}|({idxs[k-1],idxs[min(k+1,N-1)]} if k%2==1 else set())
    small={}; store={}
    cap2=cv2.VideoCapture(W+'/src.mp4'); i=0
    while i<=max(idxs):
        ok,f=cap2.read()
        if not ok: break
        if i in need: small[i]=cv2.resize(f,(270,480))
        i+=1
    class Lazy:
        def __init__(s): s.cap=cv2.VideoCapture(W+'/src.mp4'); s.pos=-1; s.cur=None
        def __getitem__(s,i):
            if i<s.pos: s.cap.set(1,i); s.pos=i-1
            while s.pos<i:
                ok,s.cur=s.cap.read(); s.pos+=1
            return s.cur
    store=Lazy()
    ow,oh=1080,1920
    c1=cv2.VideoCapture(W+'/src.mp4'); c1.set(1,int(round(1.0*sf))); _,f1=c1.read(); c1.set(1,int(round(25.0*sf))); _,f25=c1.read()
    TR=Tracker(f1,f25)
    ks=ONLY if ONLY is not None else list(range(N))+list(range(N,N+int(END_D*FPS)))
    if ONLY is None:
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{ow}x{oh}','-r','30','-i','-',
            '-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
    outs=[]
    gf=cv2.ximgproc.guidedFilter
    for k in ks:
        t=k/FPS
        if k>=N:  # animated end card
            te=t-END_T
            z=1.06-0.06*ease(te/1.2)
            e=cv2.resize(END,None,fx=z,fy=z); y0=(e.shape[0]-1920)//2; x0=(e.shape[1]-1080)//2
            fr=e[y0:y0+1920,x0:x0+1080].astype(np.float32)
            # shimmer sweep
            p=(te%2.2)/2.2
            yy,xx=np.mgrid[0:1920:8,0:1080:8].astype(np.float32)
            band=np.exp(-((xx+yy*0.5)-(p*2400-400))**2/(2*60**2))
            fr+=cv2.resize(band,(1080,1920))[...,None]*40
            # pulsing glow on button (y~1470)
            pulse=0.5+0.5*math.sin(te*5)
            yy2,xx2=np.mgrid[0:1920,0:1080].astype(np.float32)
            fr+=np.exp(-(((xx2-540)/330)**2+((yy2-1470)/70)**2))[...,None]*np.array([140,60,255])*0.35*pulse
            fr+=sparkle_layer(1920,1080,te,(540,620),0.1,30,380,seed=9)
            if te<0.15: fr+= (1-te/0.15)*120
            out=np.clip(fr,0,255).astype(np.uint8)
        else:
            f=store[idxs[k]]
            if k%2==1 and k+1<N:
                sm=[small[idxs[k-1]],small[idxs[k+1]]]
            else: sm=None
            m=mask_for(k,sm) if sm is not None else M[min(k//2,len(M)-1)].astype(np.float32)/255
            # skin pass: full hands/fingers connected to the arm or the frame border
            sm2=cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA)
            lab=cv2.GaussianBlur(cv2.cvtColor(sm2,cv2.COLOR_BGR2LAB).astype(np.float32),(0,0),1.5)
            cc=np.hypot(lab[...,1]-128,lab[...,2]-128)
            sk=((cc>13.5)&(lab[...,1]>133)&(lab[...,2]>133)&(lab[...,0]>45)).astype(np.uint8)
            sk=cv2.morphologyEx(sk,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
            sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
            seed=cv2.dilate((m>0.5).astype(np.uint8),np.ones((15,15),np.uint8))
            nn,lb,stt,_=cv2.connectedComponentsWithStats(sk)
            hand=np.zeros_like(sk)
            for j in range(1,nn):
                x,y,w_,h_,ar=stt[j]
                if ar<800: continue
                comp=lb==j
                if x==0 or y==0 or x+w_>=540 or y+h_>=960 or (seed[comp].any() and ar>3000): hand[comp]=1
            # fill holes inside hands
            inv=(1-hand).astype(np.uint8); n2,l2,s2,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
            for j in range(1,n2):
                x,y,w_,h_,ar=s2[j]
                if ar<2500 and x>0 and y>0 and x+w_<540 and y+h_<960: hand[l2==j]=1
            # colourful products held in the hand
            col=((cc>16)|((cc>9)&(lab[...,0]<60))).astype(np.uint8)
            col=cv2.morphologyEx(col,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
            hd=cv2.dilate(hand,np.ones((21,21),np.uint8))
            n3,l3,s3,_=cv2.connectedComponentsWithStats(col)
            for j in range(1,n3):
                if s3[j,4]<1200: continue
                comp=l3==j
                if hd[comp].any(): hand[comp]=1
            m=np.maximum(m,hand.astype(np.float32))
            m=cv2.resize(m,(1080,1920),interpolation=cv2.INTER_LINEAR)
            m=cv2.erode(m,np.ones((5,5),np.uint8))
            m=np.nan_to_num(np.clip(gf(f.astype(np.float32)/255,m,8,2e-3),0,1))
            m=np.maximum(m,cv2.GaussianBlur(TR.prot(f,times[k]),(0,0),1.5))
            m=cv2.GaussianBlur(m,(0,0),1.0)
            # background with slow drift
            dx=int(70+50*math.sin(t*0.25)); dy=int(120+t*3)
            bg=BG[dy:dy+1920,dx:dx+1080].astype(np.float32)
            sh=cv2.GaussianBlur(m,(0,0),22); sh=np.roll(np.roll(sh,26,0),16,1)
            bg*= (1-0.6*sh)[...,None]
            fg=grade(f).astype(np.float32)
            fr=fg*m[...,None]+bg*(1-m[...,None])
            # effects
            for c in CUTS:
                if c<=t<c+0.12: fr+= (1-(t-c)/0.12)*90
            L=leak(1920,1080,t,CUTS[0]-0.3)
            if L is not None: fr+=L
            L=leak(1920,1080,t,CUTS[1]-0.3)
            if L is not None: fr+=L
            if t<0.25: fr+= (1-t/0.25)*200
            fr+=sparkle_layer(1920,1080,t,(650,820),LID,28,430,seed=3)
            fr+=sparkle_layer(1920,1080,t,(650,700),GIFT,36,520,seed=4)
            fr+=sparkle_layer(1920,1080,t,(560,1000),0.2,22,500,seed=2)
            fr=np.clip(fr,0,255).astype(np.uint8)
            crop=fr[CY:CY+CH,CX:CX+CW]
            z=zoom_at(t)
            cw,ch=int(CW/z),int(CH/z); cx=(CW-cw)//2; cy=int((CH-ch)*0.42)
            out=cv2.resize(crop[cy:cy+ch,cx:cx+cw],(ow,oh),interpolation=cv2.INTER_CUBIC)
            # vignette
        if ONLY is not None: outs.append(out)
        else: ff.stdin.write(out.tobytes())
    if ONLY is not None:
        cv2.imwrite(W+'/comp_test.jpg',np.hstack([cv2.resize(o,(300,533)) for o in outs]))
    else:
        ff.stdin.close(); ff.wait()
    print('ok',len(ks))
main()
