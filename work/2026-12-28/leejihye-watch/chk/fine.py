import subprocess,numpy as np
for s,d in ((1081.1,10.6),(1075.8,3.8)):
    r=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(s),"-t",str(d),"-i","orig.mp4","-vn","-ac","1","-ar","16000","-af","highpass=f=200,lowpass=f=3500","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(float)
    v=[20*np.log10(np.sqrt((r[i:i+800]**2).mean())/32768+1e-6) for i in range(0,len(r)-800,800)]
    for k in range(0,len(v),20): print(round(s+k/20,2)," ".join(f"{x:.0f}" for x in v[k:k+20]))
