"""Reels y historias con música a partir de las láminas (fin de año 2026).
python3 build_videos.py  -> reel-juegos-ig.mp4, reel-juegos-fb.mp4, reel-sabores-ig.mp4, reel-sabores-fb.mp4, historia-h1/h2/h3.mp4"""
import subprocess, os
from PIL import Image, ImageFilter, ImageEnhance
D=os.path.dirname(os.path.abspath(__file__)); T='/tmp/claude-0/-home-claude-catalogostore/7378da77-fede-56b8-a405-546b6fd3d845/scratchpad/v'
MUS=os.path.join(D,'../../serie-recien-mudados/musica-tema.mp3')
def frame(v):
    im=Image.open(f'{D}/{v}.jpg').convert('RGB')
    if im.size==(1080,1920): out=im
    else:
        bg=im.resize((1080,1350)).resize((1536,1920)).crop((228,0,1308,1920)).filter(ImageFilter.GaussianBlur(40))
        bg=ImageEnhance.Brightness(bg).enhance(.45); bg.paste(im,(0,285)); out=bg
    p=f'{T}/{v}_f.png'; out.save(p); return p
def build(name,slides,dur=2.8,xf=.4,mstart=0):
    ins=[];fl=[];n=len(slides)
    L=[(4.2 if v[1] in '23' and v[0] in 'jp' else 3.0 if v[0] in 'jp' else dur) if isinstance(dur,str) else dur for v in slides]
    for i,v in enumerate(slides):
        fr=int(L[i]*30); ins+=['-loop','1','-framerate','30','-t',str(L[i]),'-i',frame(v)]
        fl.append(f"[{i}:v]scale=1188:2112,zoompan=z='1+0.05*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1,format=yuv420p[s{i}]")
    last='s0'; off=0
    for i in range(1,n):
        off+=L[i-1]-xf; fl.append(f"[{last}][s{i}]xfade=transition=fade:duration={xf}:offset={off:.2f}[x{i}]"); last=f'x{i}'
    total=sum(L)-xf*(n-1)
    fl.append(f"[{n}:a]atrim=start={mstart}:duration={total},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={total-1.2}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    cmd=['ffmpeg','-y','-v','error']+ins+['-i',MUS,'-filter_complex',';'.join(fl),'-map',f'[{last}]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart','-t',f'{total:.2f}',f'{D}/{name}.mp4']
    subprocess.run(cmd,check=True); print(name,round(total,1),'s')
build('reel-juegos-ig',['j1v','j2','j3','j4','j5','j6'],dur='auto',mstart=0)
build('reel-juegos-fb',['j1v','j2','j3','j6fb'],dur='auto',mstart=0)
build('reel-sabores-ig',['p1v','p2','p3','p4','p5','p6'],dur='auto',mstart=40)
build('reel-sabores-fb',['p1v','p2fb','p6fb'],dur='auto',mstart=40)
for h,ms in [('h1',80),('h2',100),('h3',120)]: build('historia-'+h,[h],dur=8,mstart=ms)
