import ctypes, sys, numpy as np, espeakng_loader as L
lib=ctypes.CDLL(L.get_library_path()); lib.espeak_Initialize.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_char_p,ctypes.c_int]
import os
SR=lib.espeak_Initialize(1,0,os.path.dirname(L.get_data_path()).encode(),0) 
if SR<0: SR=lib.espeak_Initialize(1,0,L.get_data_path().encode(),0)
buf=[]
CB=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(ctypes.c_short),ctypes.c_int,ctypes.c_void_p)
@CB
def cb(w,n,e):
    if w and n>0: buf.append(np.ctypeslib.as_array(w,(n,)).copy())
    return 0
lib.espeak_SetSynthCallback(cb)
def say(t,rate=170,pitch=50,rng=60,voice=b'kn'):
    buf.clear(); r=lib.espeak_SetVoiceByName(voice); lib.espeak_SetParameter(1,rate,0); lib.espeak_SetParameter(3,pitch,0); lib.espeak_SetParameter(4,rng,0)
    b=t.encode(); lib.espeak_Synth(b,len(b)+1,0,1,0,1,None,None); lib.espeak_Synchronize(); return SR,np.concatenate(buf).astype(float)/32768 if buf else np.zeros(1)
lib.espeak_TextToPhonemes.restype=ctypes.c_char_p; lib.espeak_TextToPhonemes.argtypes=[ctypes.POINTER(ctypes.c_char_p),ctypes.c_int,ctypes.c_int]
def ipa(t,voice=b'kn'):
    lib.espeak_SetVoiceByName(voice); p=ctypes.c_char_p(t.encode()); return lib.espeak_TextToPhonemes(ctypes.byref(p),1,2)
if __name__=='__main__':
    print('rate',SR)
    for w in ('ಅಯ್ಯೋ','ಆಯೋ','ಅಯ್ಯಯ್ಯೋ','ಹೂವು','ಕಾಪಿ ಕಾಪಿ'): 
        sr,x=say(w); print(w, ipa(w).decode(), round(len(x)/sr,2),'s', round(float(np.abs(x).max()),2))
    print('hi', ipa('आयो',b'hi').decode())
