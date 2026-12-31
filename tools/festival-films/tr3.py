import sys,wave,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=1)
def load(n):
    w=wave.open(n+".wav");return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def t(a,s,e):
    seg,_=m.transcribe(a[int(s*16000):int(e*16000)],language="hi",beam_size=3,temperature=0,condition_on_previous_text=False,max_new_tokens=90)
    return " ".join(x.text for x in seg)
if __name__=="__main__":
    a=load("ma")
    g=[0,8,20.4,675.1,684.35,693.55,698.25,707.4,715.4,722,731.1,738.8,745,752,759.5,766.3,772.1,785]
    for s,e in zip(g,g[1:]): print(s,e,t(a,s,e),flush=True)
    a=load("rk")
    for s,e in [(0,9),(9,18.2),(1298.9,1308.1),(1308.1,1317),(1317,1326),(1326,1338)]: print("rk",s,e,t(a,s,e),flush=True)
