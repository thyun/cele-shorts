import json,glob,re,sys
# one normalized text per video with a time index, so words split by captions are still found
def load():
    out={}
    for f in glob.glob('*.info.json'):
        v=f[:-10]; i=json.load(open(f)); g=sorted(glob.glob(v+'*.json3'))
        if not g: continue
        txt='';idx=[]
        for e in json.load(open(g[0]))['events']:
            s=''.join(x['utf8'] for x in e.get('segs',[])); 
            for c in s:
                if not c.isspace(): txt+=c; idx.append(e['tStartMs']/1000)
        out[v]=(i,txt,idx)
    return out
if __name__=='__main__':
    D=load()
    for k in sys.argv[1:]:
        print('=====',k)
        for v,(i,t,x) in D.items():
            for m in list(re.finditer(k,t))[:3]:
                s=x[m.start()]; print(f"{i['channel'][:9]} {v} {int(s//60)}:{int(s%60):02d} …{t[max(0,m.start()-45):m.end()+60]}")
