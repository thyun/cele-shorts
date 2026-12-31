import subprocess,array,math,sys
f,off,a,b=sys.argv[1],*map(float,sys.argv[2:])
x=array.array('h',subprocess.check_output(['ffmpeg','-v','error','-ss',str(a-off),'-t',str(b-a),'-i',f,'-ac','1','-ar','8000','-f','s16le','-']));n=800
v=[round(20*math.log10(max(1,math.sqrt(sum(k*k for k in x[i:i+n])/n))/32768)) for i in range(0,len(x)-n+1,n)]
for i in range(0,len(v),10): print(round(a+i/10,1),v[i:i+10])
