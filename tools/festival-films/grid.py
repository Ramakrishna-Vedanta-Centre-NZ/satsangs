from on import starts
from text import MA,rk
def track(n,t0,cnt,per,mult):
    d=starts(n,.6);t=t0;out=[t0];p=per
    miss=0
    for i in range(1,cnt):
        g=t+p;c=min(d,key=lambda x:abs(x-g))
        if abs(c-g)<.45: 
            p=.8*p+.2*(c-t);t=c
        else: t=g;miss+=1
        out.append(round(t,2))
    return out,miss
RF="tvaṁ me brahma-sanātani mā","sāradayīśvarī subhage mā"
JJ="jaya jaya jaya jagadādye mā","nārāyaṇi jaya durge mā"
RR="para-brahma-parā-śakti-jagadrūpa","dharma-rakṣaṇāya jagati deha-dhāri"
def ma_lines():
    L=[("r",x) for x in RF*2]
    for i,x in enumerate(MA,1):
        L.append((i,x+" mā"))
        if i%8==0 : L+= [("r",x) for x in RF]
    return L+[("j",x) for x in JJ*2]
ENDS={8,16,23,31,39,47,55,63,71,79,87,95,103,111}
def rk_lines():
    L=[("r",x) for x in RR*2]
    for i,x in enumerate(rk(),1):
        L.append((i,x))
        if i==19: L.append((19.5,"jaganmātṛ-darśanāya roruvan hi"))
        if i in ENDS: L+=[("r",x) for x in RR]
    return L+[("r",x) for x in RR]
if __name__=="__main__":
    a=ma_lines();g,m=track("ma",20.45,len(a)+3,5.1,1);print(len(a),m,g[-8:])
    b=rk_lines();g2,m2=track("rk",18.1,len(b)+1,9.2,2);print(len(b),m2,g2[:20],g2[-8:])
