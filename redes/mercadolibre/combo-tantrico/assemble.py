import subprocess,os
W='/home/claude/w'; OV=W+'/ov'
FONTS='/home/claude/catalogostore/tools/piezas/fonts'
MUS='/home/claude/catalogostore/redes/serie-recien-mudados/musica-tema.mp3'
VID=W+'/bgv.mp4'; VD=613/30; END=W+'/end_ml_combo_tantrico.png'; TOT=24.9
OVS=[('hook',0.15,3.6),('i1',3.9,6.85),('i2',6.95,9.05),('i3',9.12,10.42),('i4',10.5,12.55),('i5',12.62,15.45),('i6',15.6,17.95),('i7',18.02,VD-0.05)]
VO=[(0,0.1),(1,4.0),(2,6.9),(3,9.15),(4,10.5),(5,12.7),(6,15.6),(7,17.95),(8,22.9)]
PINK=r"{\c&HB34FFF&}"
SUBS=[(0.1,1.9,"Mira lo que agregaste\\Nal carrito:"),(1.9,3.9,"¡el combo "+PINK+"tántrico!"),
(4.0,6.8,"Lubricante "+PINK+"lychee,\\N{\\c&HFFFFFF&}sensación caliente."),(6.9,9.05,"Perfume con "+PINK+"feromonas\\N{\\c&HFFFFFF&}para él."),
(9.15,10.4,"La baraja "+PINK+"tántrica."),(10.5,12.5,"Labial con "+PINK+"feromonas."),(12.7,14.9,"Y el lubricante\\N"+PINK+"multiorgasmos."),
(15.6,17.85,"Todo va en su\\N"+PINK+"presentación de regalo…"),(17.95,20.2,"…y siempre te mando\\Nun "+PINK+"regalito sorpresa."),(20.25,22.45,"¡Cada vez es "+PINK+"diferente!"),(22.9,24.4,"¡Agrégalo al "+PINK+"carrito!")]
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
POP=r"{\fad(60,80)\fscx86\fscy86\t(0,140,\fscx100\fscy100)}"
L=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","","[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Sub,Archivo,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,5,3,2,70,70,300,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
# on the end card, raise subtitles above the card bottom area
for a,b,x in SUBS:
    mv=",,0,0,170," if a>=VD else ",,0,0,0,"
    L.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub{mv},{POP}{x}")
ass=W+'/subs.ass'; open(ass,'w').write("\n".join(L)+"\n")
cmd=['ffmpeg','-v','error','-y','-i',VID,'-loop','1','-t',str(TOT-VD+0.5),'-framerate','30','-i',END]
for n,_,_ in OVS: cmd+=['-loop','1','-framerate','30','-t',str(TOT),'-i',f'{OV}/{n}.png']
nv=2+len(OVS)
for i,_ in VO: cmd+=['-i',f'{W}/vo/l{i}.wav']
cmd+=['-stream_loop','-1','-i',MUS]
fc=[]
fc.append(f"[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]scale=1080:1920,fps=30,format=yuv420p,setsar=1,fade=t=in:d=0.35[v1];[v0][v1]concat=n=2:v=1:a=0[base]")
prev='base'
for k,(n,a,b) in enumerate(OVS):
    idx=2+k
    fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={a}:d=0.22:alpha=1,fade=t=out:st={b-0.2}:d=0.2:alpha=1[o{k}]")
    y=f"110+40*max(0\\,1-(t-{a})/0.3)"
    fc.append(f"[{prev}][o{k}]overlay=x=0:y='{y}':enable='between(t,{a},{b})'[b{k}]"); prev=f'b{k}'
fc.append(f"[{prev}]ass={ass}:fontsdir={FONTS}[vout]")
# audio
labs=[]
for j,(i,st) in enumerate(VO):
    ai=nv+j
    fc.append(f"[{ai}:a]aresample=48000,aformat=channel_layouts=stereo,atempo=1.04,adelay={int(st*1000)}|{int(st*1000)},apad[a{j}]")
    labs.append(f"[a{j}]")
fc.append(f"{''.join(labs)}amix=inputs={len(VO)}:normalize=0,atrim=0:{TOT},volume=1.6[voc]")
fc.append("[voc]asplit=2[vocA][vocB]")
mi=nv+len(VO)
fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOT},volume=0.30,afade=t=in:d=0.6,afade=t=out:st={TOT-1.2}:d=1.2[mus]")
fc.append("[mus][vocA]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=300[musd]")
fc.append("[vocB][musd]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
cmd+=['-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]','-t',str(TOT),
 '-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',
 W+'/out/combo-tantrico-ml.mp4']
subprocess.run(cmd,check=True)
print('ok')
