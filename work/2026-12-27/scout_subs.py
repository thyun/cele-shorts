import re,sys,json
i=sys.argv[1]
d=json.load(open(i+'.info.json')); print(d['title'],d['upload_date'],d['view_count'],d.get('license'),d['channel'],d['channel_url'],'\nDESC:',d['description'][:1500])
last='';out=[]
t=open(i+'.ko-orig.vtt').read()
for m in re.finditer(r'(\d\d:\d\d:\d\d)\.\d+ --> .*?\n(.*?)(?=\n\n|\Z)',t,re.S):
    for l in m[2].split('\n'):
        l=re.sub('<[^>]+>','',l).strip()
        if l and l!=last: out.append(m[1][3:]+' '+l); last=l
print('\n'.join(out))
