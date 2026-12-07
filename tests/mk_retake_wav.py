import numpy as np, wave
from tts_espeak import say
from scipy.signal import resample_poly
FS=48000; rng=np.random.default_rng(7)
def s(text, rate=150, pitch=50):
    x,sr=say(text, rate=rate, pitch=pitch); x=resample_poly(x, 160, 147)   # 22050 -> 48000
    nz=np.flatnonzero(np.abs(x)>0.003); x=x[max(0,nz[0]-200):nz[-1]+400]   # trim
    return x*0.5
sil=lambda t: np.zeros(int(t*FS))
P='めーるてーまは、ふゆのおもいでです。どしどし、おまちしています。'
log=[]; parts=[]; t=0.0
def add(x, label=None):
    global t
    if label: log.append((round(t,2), round(t+len(x)/FS,2), label))
    parts.append(x); t+=len(x)/FS
add(sil(1.5))
# テイク1：1回噛んで言い直し
add(s('めーるてーまは、ふゆのおもで', 84, 38), 'テイク1 NG（噛む）'); add(sil(1.2))
add(s(P, 98, 62), 'テイク1 OK'); add(sil(3.5))
# テイク2：2回言い直し
add(s('めーるてーまは', 80, 55), 'テイク2 NG1（途中で止まる）'); add(sil(0.9))
add(s('めーるてーまは、ふゆの、おもいでれす', 95, 40), 'テイク2 NG2（噛む）'); add(sil(1.4))
add(s(P, 88, 60), 'テイク2 OK'); add(sil(3.5))
# テイク3：言い直しなし
add(s(P, 92, 45), 'テイク3 OK（言い直しなし）'); add(sil(3.5))
# テイク4：3回言い直し、途中の区切りから
add(s('めーるてーまは、ふゆのおもいでです。', 100, 58), 'テイク4 前半（OK）'); add(sil(0.6))
add(s('どしどし、おまち', 82, 42), 'テイク4 NG1'); add(sil(1.0))
add(s('どしどし、おまちしてま', 96, 64), 'テイク4 NG2'); add(sil(1.1))
add(s('どしどし、おまちしてい', 86, 36), 'テイク4 NG3'); add(sil(1.3))
add(s('どしどし、おまちしています。', 90, 52), 'テイク4 OK（後半の言い直し）'); add(sil(3.0))
x=np.concatenate(parts); x=x+rng.normal(0,0.004,len(x))
y=np.int16(np.clip(x,-1,1)*32767)
with wave.open('iinaoshi_hard.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(FS); w.writeframes(y.tobytes())
print('total', round(t,1)); [print(a,b,l) for a,b,l in log]
