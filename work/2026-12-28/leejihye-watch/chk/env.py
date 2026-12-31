import subprocess,numpy as np,sys
for a in sys.argv[1:]:
    s,d=map(float,a.split(","))
    r=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(s),"-t",str(d),"-i","long.mp4","-vn","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(float)
    n=1600; print(f"\n{s}")
    v=[20*np.log10(np.sqrt((r[i:i+n]**2).mean())/32768+1e-6) for i in range(0,len(r)-n+1,n)]
    for k in range(0,len(v),10): print(round(s+k/10,1)," ".join(f"{x:4.0f}" for x in v[k:k+10]))
