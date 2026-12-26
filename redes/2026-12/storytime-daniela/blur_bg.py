"""Desenfoca el fondo de la tienda detrás de Daniela (persona + vitrina quedan nítidas).
uso: python3 blur_bg.py entrada.mp4 salida.mp4 [modelo.tflite]"""
import sys, subprocess, numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

src, dst = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 else '/tmp/selfie.tflite'
W, H, FPS = 1080, 1920, 30
COUNTER_Y = 1430  # debajo de esta línea (vitrina y maquillaje) no se desenfoca

seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=model),
    running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                        '-vf', f'scale={W}:{H},fps={FPS}', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                        '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-shortest', dst], stdin=subprocess.PIPE)

ramp = np.zeros((H, 1), np.float32)
ramp[COUNTER_Y:] = 1.0
ramp = cv2.GaussianBlur(ramp, (1, 121), 0)
ema = None
i = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    small = cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA)
    res = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(small)), int(i * 1000 / FPS))
    m = res.confidence_masks[0].numpy_view().astype(np.float32)
    if m.ndim == 3:
        m = m[..., 0]
    m = cv2.resize(m, (270, 480))
    ema = m if ema is None else 0.6 * ema + 0.4 * m
    mm = cv2.GaussianBlur(cv2.dilate(ema, np.ones((5, 5), np.uint8)), (9, 9), 0)
    mm = cv2.resize(mm, (W, H), interpolation=cv2.INTER_LINEAR)
    mm = np.maximum(mm, ramp)
    a = (np.clip(mm, 0, 1) * 255).astype(np.uint8)
    q = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    q = cv2.GaussianBlur(q, (0, 0), 6)
    bl = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
    a3 = cv2.merge([a, a, a])
    out = cv2.add(cv2.multiply(fr, a3, scale=1 / 255), cv2.multiply(bl, 255 - a3, scale=1 / 255))
    enc.stdin.write(out.tobytes())
    i += 1
enc.stdin.close(); enc.wait(); print(src, i, 'frames')
