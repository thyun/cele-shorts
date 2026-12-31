import sys
sys.path.insert(0,'..')
from flat import load
D=load()
def show(v,a,b):
    i,t,x=D[v]; print(f"\n## {i['channel']} {v} {a}-{b}"); print(''.join(c for c,s in zip(t,x) if a<=s<=b))
if len(sys.argv)>1 and sys.argv[1]=='k':
    import collections
    R=[]
    for k in sys.argv[2].split():
        h={}
        for v,(i,t,x) in D.items():
            p=t.find(k)
            if p>=0: h.setdefault(i['channel'][:7],[]).append(f"{v[:4]}@{int(x[p]//60)}:{int(x[p]%60):02d}")
        if len(h)>1: R.append((len(h),k,h))
    for n,k,h in sorted(R,key=lambda r:-r[0]): print(n,k,h)
else:
    for a in sys.argv[1:]:
        v,s,e=a.rsplit(',',2); show(v,int(s),int(e))
