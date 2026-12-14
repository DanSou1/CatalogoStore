"""Monta: video compuesto + placas + subtítulos + voz Daniela (cortada por frases) + música + efectos de sonido."""
import subprocess, sys, json, numpy as np, wave, unicodedata, re
W='/home/claude/w'; OV=W+'/ov'; FONTS='/home/claude/catalogostore/tools/piezas/fonts'
MUS='/home/claude/catalogostore/redes/serie-recien-mudados/musica-tema.mp3'
VOICE=sys.argv[1]; VID=W+'/comp.mp4'; OUT=sys.argv[2]
N=613; END_T=N/30; TOT=END_T+4.5
def norm(s): return re.sub(r'[^a-z]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
NOV=VOICE=='none'
if not NOV: subprocess.run(['ffmpeg','-v','error','-y','-i',VOICE,'-ac','1','-ar','16000',W+'/dv16.wav'],check=True)
if not NOV: subprocess.run(['ffmpeg','-v','error','-y','-i',VOICE,'-ac','2','-ar','48000',W+'/dv48.wav'],check=True)
from faster_whisper import WhisperModel
if NOV: subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=16000:cl=mono','-t','1',W+'/dv16.wav'],check=True); subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t','30',W+'/dv48.wav'],check=True)
w=wave.open(W+'/dv16.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
words=[]
for s in ([] if NOV else WhisperModel('small',device='cpu',compute_type='int8').transcribe(a,language='es',word_timestamps=True)[0]):
    words+= [(x.word.strip(),x.start,x.end) for x in s.words]
print(' '.join(f'{x}@{s:.2f}' for x,s,e in words))
# phrase anchors (first word keys), target start time, pill, subtitle
PH=[('ya',0.2,'hook','¿Ya lo agregaste al carrito?\\NMira todo lo que trae…'),
    ('lubricante',4.0,'i1','Lubricante {P}lychee{W},\\Ncon sensación caliente.'),
    ('perfume',6.5,'i2','Perfume con {P}feromonas{W},\\Npara él.'),
    ('la|lavaraja|labaraja',8.6,'i3','La baraja {P}tántrica.'),
    ('labial',10.6,'i4','Labial con {P}feromonas{W},\\Npara ella.'),
    ('y',13.0,'i5','Y el lubricante\\N{P}multiorgasmos.'),
    ('todo',15.75,'i6','Todo va en su\\N{P}caja de regalo…'),
    ('y',17.75,'i7','…y siempre te ponemos\\Nun {P}regalito sorpresa.'),
    ('agregalo',END_T+0.9,None,'¡{P}Agrégalo{W} al carrito!')]
# locate anchors sequentially
idx=0; starts=[]; aidx=[]
if NOV:
    starts=[p[1] for p in PH]; words=[('x',0,PH[-1][1]+1.2)]
for key,_,_,_ in ([] if NOV else PH):
    while idx<len(words) and norm(words[idx][0]) not in key.split('|'): idx+=1
    if idx>=len(words): raise SystemExit('no encontré '+key)
    starts.append(words[idx][1]); aidx.append(idx); idx+=1
ends=[words[j-1][2]+0.12 for j in aidx[1:]]+[words[-1][2]+0.3] if not NOV else starts[1:]+[words[-1][2]+0.3]
# the "y" in 'y el lubricante' must come after labial; handled by sequential search
segs=[]; cursor=0
for (k,tgt,pill,sub),s,e in zip(PH,starts,ends):
    st=max(tgt,cursor); d=e-s-0.02
    segs.append((s-0.04,d+0.04,st,pill,sub)); cursor=st+d+0.05
for s in segs: print('%.2f+%.2f -> %.2f %s'%s[:4])
PINK=r'{\c&HB34FFF&}'; WH=r'{\c&HFFFFFF&}'
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
POP=r"{\fad(60,80)\fscx80\fscy80\t(0,160,\fscx104\fscy104)\t(160,240,\fscx100\fscy100)}"
L=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","","[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Sub,Archivo,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,5,3,2,70,70,300,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
OVS=[]
for i,(s,d,st,pill,sub) in enumerate(segs):
    nxt=segs[i+1][2] if i+1<len(segs) else TOT
    en=min(st+d+0.35,nxt-0.02,END_T-0.03 if st<END_T else TOT) if i+1<len(segs) else TOT-0.1
    mv=",,0,0,140," if st>=END_T else ",,0,0,0,"
    L.append(f"Dialogue: 0,{ts(st)},{ts(en)},Sub{mv},{POP}"+sub.replace('{P}',PINK).replace('{W}',WH))
    if pill: OVS.append((pill,st-0.05,min(nxt,END_T)-0.05 if pill!='i7' else END_T-0.05))
open(W+'/subs2.ass','w').write("\n".join(L)+"\n")
SFX=[('boom',0.0,0.9),('sparkle',0.3,0.35)]
for pill,a,b in OVS:
    if pill!='hook': SFX+=[('whoosh',a-0.15,0.35),('pop',a+0.05,0.5)]
SFX+=[('sparkle',15.84,0.6),('sparkle',18.05,0.7),('riser',END_T-1.0,0.5),('boom',END_T,0.6),('sparkle',END_T+0.1,0.5)]
cmd=['ffmpeg','-v','error','-y','-i',VID]
for n,_,_ in OVS: cmd+=['-loop','1','-framerate','30','-t',str(TOT),'-i',f'{OV}/{n}.png']
cmd+=['-i',W+'/dv48.wav','-stream_loop','-1','-i',MUS]
for n,_,_ in SFX: cmd+=['-i',f'{W}/sfx/{n}.wav']
fc=[]; prev='0:v'
for k,(n,a,b) in enumerate(OVS):
    fc.append(f"[{1+k}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.2:alpha=1,fade=t=out:st={b-0.2:.2f}:d=0.2:alpha=1[o{k}]")
    y=f"110+60*max(0\\,1-(t-{a:.2f})/0.25)^2"
    x=f"-40*max(0\\,1-(t-{a:.2f})/0.25)"
    fc.append(f"[{prev}][o{k}]overlay=x='{x}':y='{y}':enable='between(t,{a:.2f},{b:.2f})'[b{k}]"); prev=f'b{k}'
fc.append(f"[{prev}]ass={W}/subs2.ass:fontsdir={FONTS}[vout]")
vi=1+len(OVS); mi=vi+1
vl=[]
for j,(s,d,st,_,_) in enumerate(segs):
    fc.append(f"[{vi}:a]atrim={s:.3f}:{s+d:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(0,d-0.05):.3f}:d=0.05,adelay={int(st*1000)}|{int(st*1000)},apad[v{j}]")
    vl.append(f'[v{j}]')
fc.append(f"{''.join(vl)}amix=inputs={len(vl)}:normalize=0,atrim=0:{TOT:.2f}[voc]")
fc.append("[voc]asplit=2[vocA][vocB]")
fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOT:.2f},volume=0.32,afade=t=in:d=0.5,afade=t=out:st={TOT-1.2:.2f}:d=1.2[mus]")
fc.append("[mus][vocA]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=280[musd]")
sl=[]
for j,(n,st,vol) in enumerate(SFX):
    fc.append(f"[{mi+1+j}:a]volume={vol},adelay={int(max(0,st)*1000)}|{int(max(0,st)*1000)},apad[s{j}]"); sl.append(f'[s{j}]')
fc.append(f"{''.join(sl)}amix=inputs={len(sl)}:normalize=0,atrim=0:{TOT:.2f}[fx]")
fc.append("[vocB][musd][fx]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
cmd+=['-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]','-t',f'{TOT:.2f}',
 '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',OUT]
subprocess.run(cmd,check=True); print('ok',OUT)
