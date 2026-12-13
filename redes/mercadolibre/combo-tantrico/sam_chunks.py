import torch, numpy as np, cv2, os, sys, time, shutil, gc
from sam2.build_sam import build_sam2_video_predictor
torch.set_num_threads(2)
pred=build_sam2_video_predictor("configs/sam2.1/sam2.1_hiera_t.yaml","/home/claude/w/ckpt/sam2.1_hiera_tiny.pt",device="cpu",hydra_overrides_extra=["++model.max_cond_frames_in_attn=3"])
SRC='/home/claude/w/sf2'; times=[float(x) for x in open('/home/claude/w/times2.txt')]
n=len(times); H,W=960,540; CH=70
mm=np.lib.format.open_memmap('/home/claude/w/masks_obj.npy',mode='r+' if os.path.exists('/home/claude/w/masks_obj.npy') else 'w+',dtype=np.uint8,shape=(n,2,H,W))
done_file='/home/claude/w/sam_done.txt'
start=int(open(done_file).read()) if os.path.exists(done_file) else 0
def poly(pts,dx=0,dy=0):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[((np.array(pts)+[dx,dy])/2).astype(np.int32)],1); return m.astype(bool)
OBJ=[[(394,560),(902,560),(904,1066),(394,1066)],[(176,1034),(486,1194),(400,1424),(84,1260)],[(645,314),(785,194),(986,446),(830,560)],
     [(336,330),(500,320),(516,470),(356,484)],[(110,520),(150,468),(200,466),(237,480),(292,550),(299,612),(256,662),(170,667),(108,632),(93,570)],[(620,1156),(916,1142),(926,1420),(632,1434)]]
LID=[(223,562),(760,545),(785,1075),(257,1110)]
li=next(i for i,t in enumerate(times) if t>=25.0)
def skin(im):
    lab=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32),(0,0),2); c=np.hypot(lab[...,1]-128,lab[...,2]-128)
    s=((c>17)&(lab[...,1]>134)&(lab[...,2]>134)).astype(np.uint8); s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
    nn,lb,st,_=cv2.connectedComponentsWithStats(s); keep=np.zeros_like(s)
    for j in range(1,nn):
        x,y,w,h,a=st[j]
        if a>1500 and (x==0 or y==0 or x+w>=W or y+h>=H): keep[lb==j]=1
    return keep.astype(bool)
c0=start
while c0<n-1 or (c0==0 and n>0):
    c1=min(n,c0+CH); d='/home/claude/w/chunk'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    for i in range(c0,c1): os.symlink(f'{SRC}/{i:05d}.jpg',f'{d}/{i-c0:05d}.jpg')
    st=pred.init_state(video_path=d)
    if c0==0:
        a=np.zeros((H,W),bool)
        for p in OBJ: a|=poly(p,10,0)
        pred.add_new_mask(st,0,1,a)
    else:
        prev=mm[c0]
        if prev[0].sum()>50: pred.add_new_mask(st,0,1,prev[0]>0)
        if prev[1].sum()>50: pred.add_new_mask(st,0,2,prev[1]>0)
    for fi in range(c0+ (10 if c0>0 else 0),c1,10):
        im=cv2.imread(f'{SRC}/{fi:05d}.jpg'); k=skin(im)
        if k.sum()>1500: pred.add_new_mask(st,fi-c0,2,k)
    if c0<=li<c1: pred.add_new_mask(st,li-c0,1,poly(LID))
    for fi,ids,lg in pred.propagate_in_video(st):
        m=(lg>0).numpy()[:,0]; g=c0+fi
        out=np.zeros((2,H,W),np.uint8)
        for j,o in enumerate(ids): out[o-1]=m[j]*255
        mm[g]=out
    mm.flush(); pred.reset_state(st); del st; gc.collect()
    c0=c1-1; open(done_file,'w').write(str(c0)); print('chunk done',c0,time.strftime('%X'),flush=True)
    if c1>=n: break
print('ALL DONE')
