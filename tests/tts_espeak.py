import ctypes, numpy as np, wave, sys, espeakng_loader as E
lib=ctypes.cdll.LoadLibrary(E.get_library_path())
CB=ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)
buf=[]
def cb(wav,n,ev):
    if n>0: buf.append(np.ctypeslib.as_array(wav,(n,)).copy())
    return 0
cbf=CB(cb)
sr=lib.espeak_Initialize(2, 0, E.get_data_path().encode(), 0)   # AUDIO_OUTPUT_SYNCHRONOUS
lib.espeak_SetSynthCallback(cbf)
def say(text, voice='ja', rate=150, pitch=50):
    lib.espeak_SetVoiceByName(voice.encode()); lib.espeak_SetParameter(1, rate, 0); lib.espeak_SetParameter(3, pitch, 0)
    buf.clear(); t=text.encode('utf-8')
    lib.espeak_Synth(t, len(t)+1, 0, 0, 0, 0x10, None, None)   # espeakCHARS_UTF8
    return np.concatenate(buf).astype(np.float32)/32768, sr
if __name__=='__main__':
    x,sr=say(sys.argv[1]); print(sr, len(x)/sr)
    y=np.int16(np.clip(x,-1,1)*32767)
    with wave.open('one.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())
