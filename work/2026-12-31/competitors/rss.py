import json,urllib.request,xml.etree.ElementTree as E,time,statistics as st
d=json.load(open('channels.json'));N={'a':'http://www.w3.org/2005/Atom','m':'http://search.yahoo.com/mrss/','y':'http://www.youtube.com/xml/schemas/2015'}
d['CelebDj']={'cid':'UCA-pu2gKCfA5551Y7zWk0Kg','sub':'1015','shorts':[]}
o={}
for n,r in d.items():
    try: x=E.fromstring(urllib.request.urlopen('https://www.youtube.com/feeds/videos.xml?channel_id='+r['cid'],timeout=15).read())
    except Exception as e: print(n,'ERR',e); continue
    L=[]
    for e in x.findall('a:entry',N):
        L.append(dict(id=e.find('y:videoId',N).text,date=e.find('a:published',N).text,title=e.find('a:title',N).text,views=int(e.find('.//m:statistics',N).get('views')),short='/shorts/' in e.find('a:link',N).get('href')))
    o[n]=L; s=[v for v in L if v['short']]
    print(f"\n## {n} sub {r['sub']} n={len(s)} median {st.median([v['views'] for v in s]) if s else '-'}")
    for v in s: print(v['date'][:10],v['views'],v['title'][:60])
    time.sleep(1)
json.dump(o,open('rss.json','w'),ensure_ascii=False,indent=1)
