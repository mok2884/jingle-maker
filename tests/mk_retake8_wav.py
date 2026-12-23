import numpy as np, wave
from tts_espeak import say
from scipy.signal import resample_poly
FS=48000; rng=np.random.default_rng(3)
def s(text, rate=88, pitch=50):
    x,sr=say(text, rate=rate, pitch=pitch); x=resample_poly(x,160,147)
    nz=np.flatnonzero(np.abs(x)>0.003); x=x[max(0,nz[0]-200):nz[-1]+400]; return x*0.5
sil=lambda t: np.zeros(int(t*FS))
P='まちがえたときを、かんがえて、ください。'
parts=[]; t=0.0; log=[]
def add(x, lab=None):
    global t
    if lab: log.append((round(t,2), lab))
    parts.append(x); t+=len(x)/FS
add(sil(1.0))
add(s('きょうは、ふゆの、とくしゅうです。', 86, 50), '前の文')
add(sil(0.16))                                            # 前の文から続けて読む（短い間）
add(s('まちがえたときを、かんが', 90, 48), 'NG1（前の文から続けて）')
add(sil(0.4)); add(s('あ、まちがえた', 96, 56), '（あ、まちがえた）'); add(sil(0.9))
vals=[(84,46),(92,53),(88,58),(95,44),(86,50),(90,62),(82,47)]
for k,(r,pch) in enumerate(vals[:6]):
    cut=['まちがえたとき','まちがえたときを、かん','まちがえたときを','まちがえたときを、かんがえ','まちがえた','まちがえたときを、か'][k]
    add(s(cut, r, pch), f'NG{k+2}'); add(sil(0.7+0.15*(k%3)))
add(s(P, 87, 51), 'OK（8回目）'); add(sil(2.5))
x=np.concatenate(parts)+rng.normal(0,0.003,int(t*FS)+0)[:sum(len(p) for p in parts)]
y=np.int16(np.clip(x,-1,1)*32767)
with wave.open('iinaoshi_8.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(FS); w.writeframes(y.tobytes())
print('total',round(t,1)); [print(a,l) for a,l in log]
