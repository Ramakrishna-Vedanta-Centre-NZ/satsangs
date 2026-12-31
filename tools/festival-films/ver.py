import sys,json,difflib,re
from tr3 import load,t
from grid import *
from text import strip
from indic_transliteration import sanscript
n=sys.argv[1]
L=ma_lines() if n=="ma" else rk_lines()
g,_=track(n,20.45 if n=="ma" else 18.1,len(L)+1,5.1 if n=="ma" else 9.2,1)
a=load(n)
key=lambda s:re.sub(r"[aeiou]+","a",strip(s).replace("sh","s").replace("bh","b").replace("dh","d").replace("th","t").replace("kh","k").replace("gh","g").replace("ph","p").replace("ch","c").replace("v","b"))
E=[key(x+(" rāmakṛṣṇa" if n=="rk" else "")) for _,x in L]
o=open(f"ver_{n}{sys.argv[2] if len(sys.argv)>2 else str()}.txt","w")
S=int(sys.argv[2]) if len(sys.argv)>2 else 0
for i,(k,x) in enumerate(L):
    if i<S: continue
    if n=="ma" and k=="r" and i>4 and 0: continue
    h=t(a,g[i],g[i+1]);r=key(sanscript.transliterate(h,"devanagari","iast"))
    if len(r)>90: r=r[:90]
    sc=[difflib.SequenceMatcher(None,r,e,autojunk=False).ratio() for e in E]
    lo=max(0,i-6);best=max(range(lo,min(len(E),i+7)),key=lambda j:(round(sc[j],3),-abs(j-i)))
    o.write(f"{i}\t{g[i]}\t{k}\t{sc[i]:.2f}\tbest{best-i:+d} {sc[best]:.2f}\t{x}\t{h}\n");o.flush()
o.write("done\n")
