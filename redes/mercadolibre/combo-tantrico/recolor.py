import cv2,numpy as np,sys
def lut():
    pts=[(0,(12,2,8)),(70,(34,5,16)),(110,(78,12,32)),(145,(122,24,52)),(175,(170,62,92)),(215,(222,140,160)),(255,(250,205,215))]
    L=np.zeros((256,3),np.float32)
    for i in range(256):
        for (a,ca),(b,cb) in zip(pts,pts[1:]):
            if a<=i<=b:
                t=(i-a)/(b-a); L[i]=np.array(ca)*(1-t)+np.array(cb)*t
    return L[:,::-1].astype(np.uint8)  # BGR
LUT=lut()
def weight(img):
    lab=cv2.cvtColor(img,cv2.COLOR_BGR2LAB)
    small=cv2.resize(lab,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(np.float32)
    small=cv2.GaussianBlur(small,(0,0),2)
    L,a,b=small[...,0],small[...,1]-128,small[...,2]-128
    c=np.sqrt(a*a+b*b)
    wc=np.clip((15-c)/4,0,1)
    wl=np.clip((L-38)/14,0,1)
    w=wc*wl
    # texture: objects have edges/text, the sheet is smooth
    g=small[...,0]
    lap=np.abs(cv2.Laplacian(g,cv2.CV_32F,ksize=3))
    tex=cv2.GaussianBlur(lap,(0,0),1.5)
    wt=np.clip((tex-4.5)/2,0,1)
    wt[int(wt.shape[0]*0.76):]=0
    fg=np.maximum(1-w,wt)
    fb=(fg>0.5).astype(np.uint8)*255
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))
    fb=cv2.morphologyEx(fb,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    fb=cv2.morphologyEx(fb,cv2.MORPH_CLOSE,k)
    # fill small holes
    inv=255-fb
    n,lab_,st,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
    H,W=fb.shape
    for i in range(1,n):
        x,y,ww,hh,a=st[i]
        if a<0.02*H*W and x>0 and y>0 and x+ww<W and y+hh<H:
            m=lab_==i
            mm=g[m].mean()
            if mm>128 or mm<72: fb[m]=255
    # drop tiny fg specks
    n,lab_,st,_=cv2.connectedComponentsWithStats(fb,connectivity=8)
    for i in range(1,n):
        if st[i,4]<400: fb[lab_==i]=0
    fgs=np.maximum(fb.astype(np.float32)/255,np.minimum(fg,1)*0)  
    er=cv2.erode(fb,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31)))
    band=(fb>0)&(er==0)
    soft=(np.clip((13-c)/3,0,1)*wl*255).astype(np.uint8)
    w8=(255-fb)
    w8[band]=np.maximum(w8[band],soft[band])
    w8=cv2.GaussianBlur(w8,(0,0),1.2)
    return cv2.resize(w8,(img.shape[1],img.shape[0]))
def recolor(img):
    lab=cv2.cvtColor(img,cv2.COLOR_BGR2LAB)
    L=lab[...,0]
    col=cv2.merge([cv2.LUT(L,LUT[:,i].copy()) for i in range(3)])
    return col
if __name__=='__main__':
    outs=[]
    for f in sys.argv[1:]:
        im=cv2.imread(f); w=weight(im); col=recolor(im)
        a=cv2.merge([w,w,w])
        o=(im.astype(np.uint16)*(255-a)+col.astype(np.uint16)*a)//255
        outs.append(np.vstack([cv2.resize(o.astype(np.uint8),(360,640)),cv2.resize(cv2.cvtColor(w,cv2.COLOR_GRAY2BGR),(360,640))]))
    cv2.imwrite('/home/claude/w/rc.jpg',np.hstack(outs))
