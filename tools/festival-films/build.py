import sys,os,re,json,subprocess,numpy as np,cv2,wave
from grid import *
from text import dv
W,H,FPS=1920,1080,25
B="/tmp/w/b"
PX,PY,PW,PH=56,56,620,968
IM="/tmp/w/"
def loadim(p):
    im=cv2.imread(IM+p+".jpg");assert im is not None,p;return im
# (file, focus x, focus y, caption)
MAIM=[("im/HM_Meditation_10x12_Col",.5,.2,""),("im2/M_HM_lily",.5,.4,""),("im2/M_Hm1",.5,.4,"Belur Math"),("im/Hm2",.5,.3,""),("im2/M_HM_padma",.5,.5,""),("im/Sarada-3",.52,.6,""),("im2/M_Hm3",.55,.2,""),("im2/M_HM_Statue",.5,.3,""),("im2/M_Ma_A3-24",.5,.1,""),("im2/M_HM_Leg_Stretch_10x12_Col",.92,.5,""),("im2/M_Hm8",.62,.6,""),("im2/M_Hm7",.5,.4,""),("im/Hm4",.55,.4,""),("im2/M_Hm9",.5,.4,""),("im2/M_Mothers_Temple",.52,.5,"Holy Mother’s Temple, Belur Math"),("im/Ma_A3-21",.5,.6,""),("im/motherSideview2",.45,.4,"")]
BM="Belur Math"
RKIM=[("im2/R_1_Rk5",.5,.4,""),("im2/R_Sri_Thakur_026P",.5,.3,BM),("im2/R_Sri_Thakur_005P",.45,.3,BM),("im2/R_Rk2",.5,.4,""),("im2/R_IMG_5736",.45,.5,BM),("im2/R_Sri_Thakur_013P",.6,.4,BM),("im2/R_Rk4",.55,.4,""),("im2/R_Sri_Thakur_009P",.5,.5,BM),("im2/R_Rk1",.5,.4,""),("im2/R_Sri_Thakur_018P",.5,.4,BM),("im2/R_IMG_5717",.48,.5,BM),("im2/R_RK_M_col",.5,.4,""),("im2/R_IMG_5733",.55,.3,BM),("im2/R_Sri_Thakur_003P",.45,.4,BM),("im2/R_Rk3",.5,.4,""),("im2/R_Sri_Thakur_1",.5,.3,BM),("im2/R_IMG_5739",.5,.4,BM),("im2/R_Rk6",.45,.4,""),("im2/R_Sri_Thakur_033P",.48,.5,BM),("im2/R_Sri_Thakur_037P",.5,.4,BM),("im2/R_Rk7",.5,.4,"")]
petals="".join(f'<path d="M0 0C-70 -150 -60 -260 0 -340C60 -260 70 -150 0 0Z" transform="rotate({a})"/>' for a in range(0,360,20))+"".join(f'<path d="M0 -180C-60 -300 -50 -400 0 -470C50 -400 60 -300 0 -180Z" transform="rotate({a+10})"/>' for a in range(0,360,20))
SVG=f'<svg style="position:absolute;left:798px;top:40px;opacity:.10" width="1000" height="1000" viewBox="-500 -500 1000 1000" fill="none" stroke="#FFD467" stroke-width="2.5">{petals}<circle r="110"/><circle r="482"/></svg>'
CSS=f'''@import url(node_modules/@fontsource/tiro-devanagari-sanskrit/400.css);@import url(node_modules/@fontsource/gentium-book-plus/400.css);@import url(node_modules/@fontsource/gentium-book-plus/700.css);
*{{margin:0;box-sizing:border-box}}body{{width:1920px;height:1080px;overflow:hidden;color:#FFF6E3;font-family:"Gentium Book Plus"}}
.ma{{background:radial-gradient(1300px 1000px at 70% 45%,#7c1423,#4a0a16 70%,#35060f)}}.rk{{background:radial-gradient(1300px 1000px at 70% 45%,#17406b,#0c2747 70%,#081a31)}}
.txt{{position:absolute;left:712px;right:36px;top:36px;bottom:36px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}}
.full .txt{{left:120px;right:120px;text-shadow:0 3px 22px #000,0 0 6px #000}}
.dv{{font-family:"Tiro Devanagari Sanskrit";line-height:1.3;white-space:nowrap}}.it{{line-height:1.28;white-space:nowrap}}
.on{{color:#FFD467}}.off{{color:#F3E3CB;opacity:.66}}
.gap{{height:36px;width:520px;border-bottom:3px solid #E3B75A99;margin-bottom:38px}}
.lab{{font-size:52px;color:#FFD467;margin-bottom:28px}}.src{{font-size:46px;color:#FFD467;margin-top:44px}}
.cap{{position:absolute;left:{PX+4}px;width:{PW-8}px;bottom:{H-PY-PH+4}px;padding:12px 10px 14px;text-align:center;font-size:38px;color:#FFF6E3;background:#000A;border-radius:0 0 10px 10px}}'''
FIT='''async()=>{await document.fonts.ready;let o=[];const t=document.getElementById('t');const W=t.clientWidth-8;
for(const sel of ['.dv.fit','.it.fit']){const e=[...document.querySelectorAll(sel)];if(!e.length)continue;
const r=Math.min(1,...e.map(x=>{const g=document.createRange();g.selectNodeContents(x);return W/g.getBoundingClientRect().width}));e.forEach(x=>x.style.fontSize=parseFloat(x.style.fontSize)*r+'px');o.push(Math.round(parseFloat(e[0].style.fontSize)))}
let h=0;for(const c of t.children)h+=c.getBoundingClientRect().height;return [o,Math.round(h)]}'''
def rows(x):
    if x.startswith("māyayā"): return ["māyayā’pihitatvād-","avīkṣitastu","Rāmakṛṣṇa"]
    toks=re.findall(r"[^\- ]+[\- ]?",x)
    p=min((["".join(toks[:i]),"".join(toks[i:])] for i in range(1,len(toks))),key=lambda q:(max(map(len,q)),))
    return [q.strip() for q in p]+["Rāmakṛṣṇa"]
def rkhtml(x,dbl):
    R=rows(x)
    D=[dv(q)+("-" if q.endswith("-") else "") for q in R];D[-1]+=" ॥" if dbl else " ।"
    n=len(R);a,b=(172,108) if n==2 else (146,90)
    return "".join(f'<div class="dv fit on" style="font-size:{a}px">{q}</div>' for q in D)+'<div class="gap"></div>'+"".join(f'<div class="it fit on" style="font-size:{b}px">{q}</div>' for q in R)
def mahtml(pair,on):
    D=[dv(pair[0])+" ।",dv(pair[1])+" ॥"];c=lambda i:"on" if on==i else "off"
    return "".join(f'<div class="dv fit {c(i)}" style="font-size:168px">{q}</div>' for i,q in enumerate(D))+'<div class="gap"></div>'+"".join(f'<div class="it fit {c(i)}" style="font-size:106px">{q}</div>' for i,q in enumerate(pair))
def quote(l,q,s,z=92): return f'<div class="lab">{l}</div><div style="font-size:{z}px;line-height:1.28">{q}</div><div class="src">{s}</div>'
def title(d,e,s): return f'<div class="dv fit on" style="font-size:172px">{d}</div><div class="it fit" style="font-size:112px;font-weight:700;line-height:1.2;margin-top:10px">{e}</div><div class="src" style="font-size:58px;color:#FFF6E3">{s}</div>'
def card(big,small,z=104): return f'<div style="font-size:{z}px;line-height:1.25">{big}</div><div class="src" style="font-size:56px">{small}</div>'
JAI=lambda d,e:f'<div class="dv fit on" style="font-size:150px">{d[0]}</div><div class="dv fit on" style="font-size:150px">{d[1]}</div><div class="gap"></div><div class="it fit on" style="font-size:100px">{e[0]}</div><div class="it fit on" style="font-size:100px">{e[1]}</div>'
def script(n):
    """list of (start, html, imagekey) ; imagekey=('full',file,fx,fy)|('img',idx) ; times on film clock"""
    S=[]
    if n=="ma":
        IMG=MAIM;HM="The Gospel of the Holy Mother"
        intro=[(9,("full","im2/B_Belur22",.5,.5),title("श्रीसारदानामसंकीर्तनम्","Śrī Sāradā Nāma Saṁkīrtanam","Birthday of Holy Mother Sri Sarada Devi<br>1 January 2027")),
         (13,("img",1),quote("Teaching of Holy Mother","“Learn to make the whole world your own. No one is a stranger. The whole world is your own.”",HM)),
         (12,("img",3),quote("Teaching of Holy Mother","“God has given the fingers that they may be blessed by repeating His Name with them.”",HM)),
         (12,("img",9),quote("Teaching of Holy Mother","“The repetition of the name of God will gradually remove impurities.”",HM))]
        off=sum(x[0] for x in intro)
        L=ma_lines();g,_=track("ma",20.45,len(L)+1,5.1,1);g=g[:len(L)]
        for x,s in zip(list(JJ)*4,[707.4,711.4,715.4,719.45,723.3,727.2,731.1,735.0]): L.append(("j",x));g.append(s)
        L+= [("r",x) for x in RF];g+=[738.8,742.75]
        t=0
        for d,k,h in intro: S.append((t,h,k));t+=d
        S.append((off,card("Let us sing together","The line being sung turns gold"),("img",0)))
        for i in range(0,len(L),2):
            p=(L[i][1],L[i+1][1]);k=("img",(i//4)%len(IMG))
            for o in (0,1): S.append((off+(g[i+o]-(4.5 if i+o==0 else .3)),mahtml(p,o),k))
        S.append((off+752.5,JAI(("इति श्रीसारदानाम-","संकीर्तनं समाप्तम् ॥"),("iti śrīsāradā-nāma-","saṁkīrtanaṁ samāptam")),("img",0)))
        S.append((off+762,JAI(("जय श्रीसारदा","महामायी की जय"),("jay śrī sāradā","mahāmāyī kī jay")),("img",4)))
        e=off+772.5
        S.append((e,quote("Holy Mother’s blessing","“My child, I bless you from my heart that you live long, attain devotion, and enjoy peace.”",HM),("img",2)))
        S.append((e+15,card("May Holy Mother<br>bless us all","Ramakrishna Vedanta Centre, New Zealand<br>www.vedanta.nz",120),("full","im2/B_Belur1",.5,.5)))
        return S,e+25,off,772.5
    IMG=RKIM;G="The Gospel of Sri Ramakrishna"
    intro=[(9,("full","im2/B_Belur5",.5,.5),title("श्रीरामकृष्णनामसंकीर्तनम्","Śrī Rāmakṛṣṇa Nāma Saṁkīrtanam","Kalpataru Day<br>1 January 2027")),
     (12,("img",0),quote("Teaching of Sri Ramakrishna","“Cry to the Lord with an intensely yearning heart and you will certainly see Him.”",G)),
     (12,("img",8),quote("Teaching of Sri Ramakrishna","“If a man repeats the name of God, his body, mind, and everything become pure.”",G)),
     (14,("img",3),quote("Teaching of Sri Ramakrishna","“Keep your mind on God. Don’t forget Him. God will certainly reveal Himself to you if you pray to Him with sincerity.”",G,82))]
    off=sum(x[0] for x in intro);t=0
    for d,k,h in intro: S.append((t,h,k));t+=d
    S.append((off,card("Let us sing together","Each line appears as it is sung"),("img",0)))
    L=rk_lines();g,_=track("rk",18.1,len(L),9.2,2)
    for i,(k,x) in enumerate(L):
        S.append((off+g[i]-(4 if i==0 else .4),rkhtml(x,i%2),("img",(i//2)%len(IMG))))
    e=off+1337
    S.append((e,quote("Kalpataru Day blessing, 1 January 1886","“What more shall I say?<br>I bless you all.<br>Be illumined!”",G+", Introduction",108),("img",15)))
    S.append((e+15,card("May Sri Ramakrishna<br>bless us all","Ramakrishna Vedanta Centre, New Zealand<br>www.vedanta.nz",120),("full","im2/B_Belur1",.5,.5)))
    return S,e+25,off,1337
def shoot(n,S):
    from playwright.sync_api import sync_playwright
    IMG=MAIM if n=="ma" else RKIM;out=[];cache={};os.chdir(B)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--allow-file-access-from-files"]);pg=b.new_page(viewport={"width":W,"height":H})
        for i,(t,h,k) in enumerate(S):
            cap=IMG[k[1]][3] if k[0]=="img" else ""
            key=(h,k[0])
            if key not in cache:
                full=k[0]=="full"
                open("cur.html","w").write(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><body class="{"full" if full else n}">{"" if full else SVG}<div class="txt" id="t">{h}</div>')
                pg.goto(f"file://{B}/cur.html");r=pg.evaluate(FIT)
                if r[1]>1008: print("TALL",r,h[:120])
                f=f"/tmp/w/film/{n}_{len(cache):03d}.png";pg.screenshot(path=f,omit_background=full);cache[key]=f
                if r[0] and min(r[0])<70: print("small",r,re.sub("<[^>]+>"," ",h)[:140])
            out.append(cache[key])
        caps={}
        for c in {x[3] for x in IMG if x[3]}:
            open("cur.html","w").write(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><body><div class="cap">{c}</div>');pg.goto(f"file://{B}/cur.html");pg.evaluate("document.fonts.ready");f=f"/tmp/w/film/{n}_cap{len(caps)}.png";pg.screenshot(path=f,omit_background=True);caps[c]=f
        b.close()
    return out,caps
def mask():
    m=np.zeros((PH*4,PW*4),np.uint8);r=56;a,b=PW*4-1,PH*4-1
    cv2.rectangle(m,(r,0),(a-r,b),255,-1);cv2.rectangle(m,(0,r),(a,b-r),255,-1)
    for x in(r,a-r):
        for y in(r,b-r): cv2.circle(m,(x,y),r,255,-1)
    return cv2.resize(m,(PW,PH),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
def ken(im,w,h,u,fx,fy,seed):
    ih,iw=im.shape[:2];z=1+.09*(u if seed%2==0 else 1-u)
    s=max(w/iw,h/ih)*z;cw,ch=w/s,h/s
    x=(iw-cw)*min(1,max(0,fx));y=(ih-ch)*min(1,max(0,fy))
    return cv2.warpAffine(im,np.array([[s,0,-x*s],[0,s,-y*s]],np.float32),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def pre(im,w,h):
    s=max(w/im.shape[1],h/im.shape[0])*1.12
    return cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
def film(n,t0=0,t1=None,outp=None,crf=21):
    S,end,off,alen=script(n);pngs,caps=shoot(n,S);IMG=MAIM if n=="ma" else RKIM
    t1=t1 or end
    M=mask();bord=None
    # picture segments
    seg=[]
    for i,(t,h,k) in enumerate(S):
        e=S[i+1][0] if i+1<len(S) else end
        if seg and seg[-1][2]==k: seg[-1][1]=e
        else: seg.append([t,e,k])
    capi={c:cv2.imread(f,-1)[PY:PY+PH,PX:PX+PW].astype(np.float32) for c,f in caps.items()}
    pc={}
    def pic(j):
        if j not in pc:
            if len(pc)>4: pc.pop(min(pc))
            k=seg[j][2];f,fx,fy=(k[1:] if k[0]=="full" else IMG[k[1]][:3]);w,h=(W,H) if k[0]=="full" else (PW,PH)
            im=pre(loadim(f),w,h)
            if k[0]=="full": im=(im*.5).astype(np.uint8)
            pc[j]=im
        return pc[j]
    def photo(j,t):
        a,e,k=seg[j];u=min(1,max(0,(t-a)/(e-a+1)));fx,fy=(k[2:] if k[0]=="full" else IMG[k[1]][1:3]);w,h=(W,H) if k[0]=="full" else (PW,PH)
        r=ken(pic(j),w,h,u,fx,fy,j)
        if k[0]=="img" and IMG[k[1]][3]:
            c=capi[IMG[k[1]][3]];sl=slice(PH-110,PH);al=c[sl,:,3:]/255;r[sl]=(r[sl]*(1-al)+c[sl,:,:3]*al).astype(np.uint8)
        return r
    bc={}
    def base(i):
        if i not in bc:
            if len(bc)>4: bc.pop(min(bc))
            b=cv2.imread(pngs[i],-1)
            if S[i][2][0]=="full": bc[i]=(b[...,:3].astype(np.float32),b[...,3:].astype(np.float32)/255)
            else:
                b=b[...,:3].copy();cv2.rectangle(b,(0,0),(0,0),0)
                g=np.zeros((PH+8,PW+8),np.uint8);mm=cv2.resize((M[...,0]*255).astype(np.uint8),(PW+8,PH+8))[...,None]/255.
                r=b[PY-4:PY+PH+4,PX-4:PX+PW+4];r[:]=(r*(1-mm)+np.array([90,183,227])*mm).astype(np.uint8);bc[i]=b
        return bc[i]
    Mi=(M*255).astype(np.uint8)
    def comp(i,j,t,ph=None):
        if S[i][2][0]=="full":
            c,a=base(i);p=photo(j,t);return (p*(1-a)+c*a).astype(np.uint8)
        f=base(i).copy();ph=photo(j,t) if ph is None else ph
        r=f[PY:PY+PH,PX:PX+PW];r[14:-14]=ph[14:-14]
        for s in (slice(0,14),slice(PH-14,PH)): r[s]=(r[s]*(1-M[s])+ph[s]*M[s]).astype(np.uint8)
        return f
    au={"ma":"Maa Sarada Birthday/Sri Sarada Nama Sankirtan by Swami Sarvagananda.mp3","rk":"Sri Ramakrishna Birthday/Sri Ramakrishna Nama Sankirtan By Sw. Sarvagananda.mp3"}[n]
    outp=outp or f"/tmp/w/film/{n}.mp4"
    fc=f"[1:a]atrim=0:{alen},afade=out:st={alen-1.5}:d=1.5,aresample=44100,aformat=channel_layouts=stereo,adelay={int(off*1000)}:all=1[a];[2:a]aresample=44100,aformat=channel_layouts=stereo[d];[a][d]amix=inputs=2:normalize=0:duration=longest,atrim={t0}:{t1},asetpts=PTS-STARTPTS[o]"
    ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","/mnt/user-data/uploads/Birthdays of the Trio/"+au,"-i",f"/tmp/w/film/{n}_drone.wav","-filter_complex",fc,"-map","0:v","-map","[o]","-c:v","libx264","-preset","veryfast","-crf",str(crf),"-maxrate","2500k","-bufsize","6M","-g","100","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",outp],stdin=subprocess.PIPE)
    i=j=0;last=None
    for fr in range(int(t0*FPS),int(t1*FPS)):
        t=fr/FPS
        while i+1<len(S) and S[i+1][0]<=t:i+=1
        while j+1<len(seg) and seg[j+1][0]<=t:j+=1
        dt=t-S[i][0];dj=t-seg[j][0];full=S[i][2][0]=="full" or (i and S[i-1][2][0]=="full")
        if full:
            f=comp(i,j,t)
            if i and dt<1: f=cv2.addWeighted(comp(i-1,j-1 if dj<1.01 and j else j,t),1-dt,f,dt,0)
        else:
            ph=photo(j,t)
            if j and dj<1.2: ph=cv2.addWeighted(photo(j-1,t),1-dj/1.2,ph,dj/1.2,0)
            f=comp(i,j,t,ph);X=.8 if S[i][2]!=S[i-1][2] else .4
            if i and dt<X: f=cv2.addWeighted(comp(i-1,j,t,ph),1-dt/X,f,dt/X,0)
        if t<1.2: f=(f*(t/1.2)).astype(np.uint8)
        if end-t<2: f=(f*max(0,(end-t)/2)).astype(np.uint8)
        ff.stdin.write(f.tobytes())
        if fr%2500==0: print(n,round(t),flush=True)
    ff.stdin.close();print("rc",ff.wait(),end)
def drone(n):
    S,end,off,al=script(n);sr=44100
    # tonic pitch class estimate
    w=wave.open(f"/tmp/w/{n}.wav");x=np.frombuffer(w.readframes(16000*140),np.int16)[16000*20:].astype(float)
    F=np.abs(np.fft.rfft(x*np.hanning(len(x))));fq=np.fft.rfftfreq(len(x),1/16000);best=(0,)
    for c in np.arange(0,12,.1):
        f0=55*2**(c/12);s=0
        for o in range(1,5):
            for r,wt in((1,1),(1.5,.7)):
                f=f0*2**o*r;s+=wt*F[(fq>f*.997)&(fq<f*1.003)].sum()
        best=max(best,(s,f0))
    f0=best[1]*2
    while f0>150: f0/=2
    print(n,"tonic",f0)
    T=int(sr*end);y=np.zeros(T+sr*8);rng=np.random.default_rng(1)
    def pluck(f,d=7):
        t=np.arange(int(sr*d))/sr;s=sum(np.sin(2*np.pi*f*k*t*(1+.00002*k))*np.exp(-t*(.35+.12*k))*(1/k**.9)*(1+.5*np.sin(2*np.pi*.25*t+k)) for k in range(1,14));return s*np.minimum(1,t/.02)
    P=[pluck(f0*1.5),pluck(f0*2),pluck(f0*2),pluck(f0)]
    def run(a,b,fi,fo):
        t=a;k=0;z=np.zeros_like(y)
        while t<b-.5:
            i=int(t*sr);p=P[k%4];q=p[:max(0,len(z)-i)];z[i:i+len(q)]+=q;t+=1.05;k+=1
        e=np.interp(np.arange(len(z))/sr,[a,a+fi,b-fo,b],[0,1,1,0],left=0,right=0);return z*e
    y=run(0,off+3,2,4)+run(off+al-1,end,3,4);y=y[:T]/np.abs(y).max()*.16
    o=wave.open(f"/tmp/w/film/{n}_drone.wav","w");o.setparams((1,2,sr,0,"NONE",""));o.writeframes((y*32767).astype(np.int16).tobytes());o.close()
if __name__=="__main__":
    n=sys.argv[1];os.makedirs("/tmp/w/film",exist_ok=True)
    if len(sys.argv)<4 or not os.path.exists(f"/tmp/w/film/{n}_drone.wav"): drone(n)
    if len(sys.argv)>3: film(n,float(sys.argv[2]),float(sys.argv[3]),sys.argv[4])
    else: film(n)
