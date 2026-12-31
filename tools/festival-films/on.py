# phrase starts: dips in energy followed by strong rise
import wave,numpy as np,sys
def env(n):
    w=wave.open(f"/tmp/w/{n}.wav");a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)
    h=800;return np.sqrt(np.add.reduceat(a**2,np.arange(0,len(a)-h,h))/h)
def starts(n,thr=.45):
    e=env(n);k=np.convolve(e,np.ones(4)/4,'same');r=[]
    for i in range(20,len(k)-20):
        loc=np.median(k[max(0,i-60):i+60])
        if k[i-3]<thr*loc and k[i+3]>.8*loc and k[i+3]-k[i-3]==max(k[j+3]-k[j-3] for j in range(max(3,i-8),min(len(k)-3,i+9))): r.append(round(i*.05,2))
    return r
if __name__=="__main__":
    r=starts(sys.argv[1]);print(len(r));print(" ".join(f"{x}(+{x-y:.1f})" for x,y in zip(r,[0]+r)))
