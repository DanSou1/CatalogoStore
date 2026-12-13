import numpy as np, wave
SR=48000
def save(n,x):
    x=np.clip(x,-1,1); s=(x*32767).astype(np.int16)
    st=np.stack([s,s],1)
    w=wave.open(f'/home/claude/w/sfx/{n}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
rng=np.random.default_rng(1)
def bp(x,f0,f1,q=6):
    # simple time-varying bandpass via resonant filter
    y=np.zeros_like(x); y1=y2=0.0; n=len(x)
    for i in range(n):
        f=f0+(f1-f0)*i/n; w=2*np.pi*f/SR; r=1-w/q
        a1=-2*r*np.cos(w); a2=r*r
        v=x[i]-a1*y1-a2*y2; y[i]=v; y2=y1; y1=v
    return y/np.max(np.abs(y)+1e-9)
# whoosh
d=0.45; t=np.arange(int(SR*d))/SR
env=np.sin(np.pi*t/d)**2
save('whoosh',bp(rng.normal(0,1,len(t)),400,3200,4)*env*0.5)
# pop
d=0.12; t=np.arange(int(SR*d))/SR
f=900*np.exp(-t*25)+300
save('pop',np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*40)*0.7)
# sparkle chime
d=1.6; t=np.arange(int(SR*d))/SR; x=np.zeros_like(t)
for k,(fr,st) in enumerate([(2093,0),(2637,0.07),(3136,0.14),(4186,0.22),(3520,0.3)]):
    tt=np.clip(t-st,0,None); x+=(t>=st)*np.sin(2*np.pi*fr*tt)*np.exp(-tt*5)*0.22
    x+=(t>=st)*np.sin(2*np.pi*fr*2.01*tt)*np.exp(-tt*8)*0.06
save('sparkle',x)
# soft impact / boom for intro
d=0.9; t=np.arange(int(SR*d))/SR
f=120*np.exp(-t*6)+45
save('boom',(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*5)*0.8+rng.normal(0,1,len(t))*np.exp(-t*30)*0.15))
# riser into end card
d=1.0; t=np.arange(int(SR*d))/SR
save('riser',bp(rng.normal(0,1,len(t)),300,5000,3)*(t/d)**2*0.45)
print('ok')
