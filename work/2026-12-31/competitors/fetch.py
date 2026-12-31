# Sequential, logged-out: resolve channel from a known short, then list its latest 60 shorts.
import subprocess,json,time,sys
from concurrent.futures import ThreadPoolExecutor
S=dict(l.split('=') for l in """트렌드바구니=0CTSHnSNXFg
쇼핑이멀전시=cjGRqkHo90Q
셀럽힛템=EpDzI3VKhgM
내일도예뻐=aUFqP_ftJNA
찐예쁨=NsnGcsMDZu0
짱짱이픽=9_cnIBd9TCY
셀럽도감=ZPbLwvvh3C0
만템=BDAjUIBTjfY
줍줍걸=pcjpUReL5b0
원픽꿀템=Qw--qb1v9lI
셀럽템노트=e2__Kqwb9eU
뭣쓰길래=klunmdUFN4U
웃는양파=vF0FM4LweAo
A안경I=E9hmVYVa7OY""".splitlines())
def run(a): return subprocess.run(a,capture_output=True,text=True,timeout=80).stdout.strip()
def one(kv):
    n,v=kv
    c=run(['yt-dlp','--no-warnings','--skip-download','--print','%(channel_id)s|%(channel_follower_count)s','https://www.youtube.com/watch?v='+v])
    if '|' not in c: return n,None
    cid,sub=c.split('|')
    t=run(['yt-dlp','--no-warnings','--flat-playlist','--playlist-end','60','--print','%(id)s\t%(view_count)s\t%(title)s',f'https://www.youtube.com/channel/{cid}/shorts'])
    return n,dict(cid=cid,sub=sub,shorts=[l.split('\t') for l in t.splitlines()])
out={}
with ThreadPoolExecutor(2) as ex:
    for n,r in ex.map(one,S.items()):
        out[n]=r; print(n,r and (r['sub'],len(r['shorts']),r['shorts'][:1]),flush=True)
json.dump(out,open('channels.json','w'),ensure_ascii=False,indent=1)
