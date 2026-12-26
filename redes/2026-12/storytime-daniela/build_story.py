"""Storytime con Daniela · "La clienta que salió corriendo".
Daniela (MAGI-2, fondo desenfocado con blur_bg.py) cuenta la historia mientras se maquilla;
las escenas de la pareja (Kling 4.5, 480p) entran como flashback con grano y viñeta.
"""
import subprocess, os
W = os.path.dirname(os.path.abspath(__file__))
C = "/home/claude/catalogostore/tools/piezas"
FONTS = os.path.join(C, "fonts")
T = lambda p: os.path.join(W, "tomas", p)
MUSIC = "/home/claude/catalogostore/redes/serie-recien-mudados/musica-tema.mp3"
END = os.path.join(W, "end_sinpena.png")
PINK, WHITE = r"{\c&HB34FFF&}", r"{\c&HFFFFFF&}"
XF = 0.12

# (src, inicio, fin|duración, tipo, volumen del audio original)
SHOTS = [
    (T("d1b.mp4"), 0.0, 7.12, "d", 1.0),
    (T("c1.mp4"), 0.3, 4.6, "c", 0.0),
    (T("d2b.mp4"), 0.0, 6.16, "d", 1.0),
    (T("c1.mp4"), 4.6, 10.0, "c", 0.0),
    (T("d3b.mp4"), 0.0, 7.12, "d", 1.0),
    (T("c2.mp4"), 0.0, 7.0, "c", 0.45),
    (T("d4b.mp4"), 0.0, 7.12, "d", 1.0),
    (END, 0, 3.6, "card", 0.0),
]
SUBS = [
    (0, 0.0, 1.9, "Les cuento lo que me\\Npasó en la tienda."), (0, 2.2, 3.5, "Llega una pareja:"),
    (0, 3.6, 4.9, "él, " + PINK + "feliz…"), (0, 5.1, 7.1, "y ella, " + PINK + "escondida\\Ndetrás de él."),
    (2, 0.0, 1.8, "Le digo: “¿Buscan algo\\Nen especial?”"), (2, 2.0, 4.2, "Y ella: “No, no, solo\\Nestamos mirando…”"),
    (2, 4.2, 6.1, PINK + "Roja como un tomate."),
    (4, 0.0, 1.9, "Y entre más vitrinas\\Nmiraban,"), (4, 1.9, 3.6, "más " + PINK + "roja" + WHITE + " se ponía:"),
    (4, 3.9, 5.0, "“¡Qué pena!”"), (4, 5.0, 7.0, "“Si mi mamá me ve,\\N" + PINK + "¡me mata!”"),
    (6, 0.0, 1.6, PINK + "¡Y salió corriendo!"), (6, 1.6, 4.2, "Mija, esto no es pecado,\\Nes " + PINK + "bienestar."),
    (6, 4.2, 5.6, "Hablarlo los une."), (6, 5.6, 7.1, "Vuelvan… " + PINK + "sin pena."),
]
LABELS = [(1, "LO QUE PASÓ"), (3, "LO QUE PASÓ"), (5, "LO QUE PASÓ")]

def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
POP = r"{\fad(60,80)\fscx86\fscy86\t(0,140,\fscx100\fscy100)}"

def build():
    tmp = os.path.join(W, "_tmp"); os.makedirs(tmp, exist_ok=True)
    parts, durs = [], []
    for i, (src, ss, se, kind, vol) in enumerate(SHOTS):
        dur = se if kind == "card" else se - ss
        n = int(round(dur * 30)); out = os.path.join(tmp, f"s{i}.mov")
        if kind == "card":
            zp = f"zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30"
            cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                   "-frames:v", str(n), "-vf", f"scale=1080:1920,{zp},format=yuv420p", "-t", f"{n/30:.3f}"]
        else:
            if kind == "c":   # flashback: escalar, cálido, grano, viñeta y un zoom lento
                vf = ("fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,"
                      "colorbalance=rs=.06:gs=.02:bs=-.05,eq=saturation=0.88:contrast=1.05,"
                      "noise=alls=9:allf=t,vignette=PI/4.5,"
                      f"zoompan=z='1.02+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30")
            else:             # Daniela: cámara de celular quieta, apenas un empuje
                vf = (f"fps=30,scale=1080:1920,eq=contrast=1.03:saturation=1.04,"
                      f"zoompan=z='1+0.03*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30")
            af = f"aresample=48000,aformat=channel_layouts=stereo,volume={vol},afade=t=out:st={max(dur-0.25,0):.2f}:d=0.25,apad"
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", src, "-frames:v", str(n), "-t", f"{n/30:.3f}",
                   "-vf", vf + ",format=yuv420p", "-af", af]
        subprocess.run(cmd + ["-r", "30", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-c:a", "pcm_s16le", out], check=True)
        vd = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration",
                                  "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip())
        parts.append(out); durs.append(vd)
    starts, t = [], 0.0
    for i, d in enumerate(durs):
        starts.append(t); t += d - (XF if i < len(durs) - 1 else 0)
    total = t
    at = lambda k, s: starts[k] + s
    L = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         "Style: Sub,Archivo,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,5,3,2,70,70,560,1",
         "Style: Hook1,Archivo,42,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,8,0,1,4,2,8,70,70,105,1",
         "Style: Hook2,Archivo,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,6,3,8,60,60,158,1",
         "Style: Lbl,Archivo,38,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,-1,0,0,0,100,100,6,0,3,14,0,7,60,60,250,1",
         "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    L.append(f"Dialogue: 1,{ts(0)},{ts(3.2)},Hook1,,0,0,0,,{{\\fad(0,200)}}{PINK}STORYTIME")
    L.append(f"Dialogue: 1,{ts(0)},{ts(3.2)},Hook2,,0,0,0,,{{\\fad(0,200)}}La clienta que\\Nsalió corriendo")
    for k, a, b, txt in SUBS:
        end = starts[k] + durs[k] - XF
        A0, B0 = max(starts[k], at(k, a)), min(end, at(k, b))
        if B0 > A0 + 0.2:
            L.append(f"Dialogue: 0,{ts(A0)},{ts(B0)},Sub,,0,0,0,,{POP}{txt}")
    for k, txt in LABELS:
        L.append(f"Dialogue: 2,{ts(starts[k]+0.1)},{ts(starts[k]+durs[k]-XF)},Lbl,,0,0,0,,{{\\fad(120,120)\\3c&HB34FFF&}}● {txt}")
    ass = os.path.join(W, "story.ass"); open(ass, "w").write("\n".join(L) + "\n")
    ins, fc = [], []
    for p in parts: ins += ["-i", p]
    v, a = "[0:v]", "[0:a]"
    for i in range(1, len(parts)):
        fc.append(f"{v}[{i}:v]xfade=transition=fade:duration={XF}:offset={starts[i]:.3f}[v{i}]")
        fc.append(f"{a}[{i}:a]acrossfade=d={XF}:c1=tri:c2=tri[a{i}]")
        v, a = f"[v{i}]", f"[a{i}]"
    fc.append(f"{v}ass={ass}:fontsdir={FONTS}[vout]")
    fc.append(f"{a}volume=0.95,asplit=2[dlg][sc]")
    ins += ["-stream_loop", "-1", "-i", MUSIC]; mi = len(parts)
    fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22,afade=t=in:st=0:d=0.8,"
              f"afade=t=out:st={total-1.8:.2f}:d=1.8[m]")
    fc.append("[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[md]")
    fc.append(f"anoisesrc=color=brown:amplitude=0.01:r=48000:d={total:.2f},lowpass=f=500,highpass=f=60,"
              f"aformat=channel_layouts=stereo[room]")
    fc.append("[dlg][md][room]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.93[aout]")
    final = os.path.join(W, "storytime-daniela-sin-pena.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
                    "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final], check=True)
    print("total", round(total, 2), final)

if __name__ == "__main__":
    build()
