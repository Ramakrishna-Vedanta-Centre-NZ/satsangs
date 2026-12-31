import subprocess as sp,sys,os
import build
def run(*a): sp.run(a,check=True)
def kf(p):
    o=sp.run(["ffprobe","-v","error","-select_streams","v","-skip_frame","nokey","-show_entries","frame=pts_time","-of","csv=p=0",p],capture_output=True,text=True).stdout
    return [float(x.strip(",")) for x in o.split()]
S,*_=build.script("rk");i=[k for k,s in enumerate(S) if "roruvan" in s[1]][0]
a,b=S[i][0],S[i+1][0]+1.5;print("screen",a,S[i+1][0])
W=1920
for tag,src,scale in(("hi","film/rk.mp4",0),("ph","ph_rk.mp4",1)):
    K=kf(src);k1=max(k for k in K if k<a-.1);k2=min(k for k in K if k>b);print(tag,k1,k2)
    build.film("rk",k1,k2,f"/tmp/w/seg_{tag}.mp4",crf=12 if scale else 21);os.chdir("/tmp/w")
    if scale:
        run("ffmpeg","-v","error","-y","-i","seg_ph.mp4","-an","-vf","scale=1280:720:flags=lanczos","-c:v","libx264","-preset","fast","-crf","25","-maxrate","380k","-bufsize","1500k","-g","100","-pix_fmt","yuv420p","mid.mp4")
    else: run("ffmpeg","-v","error","-y","-i","seg_hi.mp4","-an","-c","copy","mid.mp4")
    for f in os.listdir("."):
        if f.startswith("part"): os.remove(f)
    run("ffmpeg","-v","error","-y","-i",src,"-an","-c","copy","-f","segment","-segment_times",f"{k1-.02},{k2-.02}","-reset_timestamps","1","part%d.mp4")
    assert sorted(f for f in os.listdir(".") if f.startswith("part"))==["part0.mp4","part1.mp4","part2.mp4"]
    open("cc.txt","w").write("file part0.mp4\nfile mid.mp4\nfile part2.mp4\n")
    run("ffmpeg","-v","error","-y","-f","concat","-i","cc.txt","-i","rk_new.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","96k" if scale else "160k","-movflags","+faststart",f"fix_{tag}.mp4")
    for p in(src,f"fix_{tag}.mp4"):
        print(p,sp.run(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets,duration","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip())
