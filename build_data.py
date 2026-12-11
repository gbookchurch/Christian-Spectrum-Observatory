import json, sys, collections, datetime, math
from pathlib import Path
from openpyxl import load_workbook
P=Path(__file__).parent
M=json.loads((P/'quiz-meta.json').read_text())
AX=M['AXES']; Q=M['Q']; K=30
AXCOL={'theo':('神學立場','神學分數'),'salv':('救恩觀','救恩分數'),'gift':('恩賜立場','恩賜分數'),'wors':('敬拜取向','敬拜分數'),'gov':('教會治理',None),'poli':('政治立場','政治分數')}
SUB={'theo':['神學_聖經觀','神學_核心信仰','神學_面對現代與文化'],'poli':['政治_經濟與分配','政治_政府角色','政治_社會與能源議題']}
GOV=['牧師主導','長老制','會眾制','牧師主導＋長老制','牧師主導＋會眾制','長老制＋會眾制']
ALIASES={'其他獨立教會':'其他獨立／非宗派教會','靈糧堂／靈恩教會':'靈糧堂／其他靈恩教會'}
def scrub(c, labels):
    vals=[int(c.get(x,0)) for x in labels]; small=[i for i,v in enumerate(vals) if 0<v<K]
    if len(small)==1:
        candidates=[i for i,v in enumerate(vals) if v>=K]
        if candidates: small.append(min(candidates,key=lambda i:vals[i]))
    return {'labels':labels,'counts':[None if i in small else v for i,v in enumerate(vals)],'hidden':sum(vals[i] for i in small),'n':sum(vals)}
def stats(rows):
    out={'n':len(rows),'axes':{},'questions':[], 'fear':scrub(collections.Counter(r['最怕失去'] for r in rows),M['BONUS']['o'])}
    for k,a in AX.items():
        z,score=AXCOL[k]; labels=GOV if k=='gov' else [x['name'] for x in a['zones']]
        item={'zones':scrub(collections.Counter(r[z] for r in rows),labels)}
        if score:
            vs=sorted(float(r[score]) for r in rows if isinstance(r[score],(float,int)) and a['min']<=r[score]<=a['max'])
            if len(vs)>=K:
                step=math.ceil((a['max']-a['min']+1)/12); ranges=[(i,min(i+step-1,a['max'])) for i in range(a['min'],a['max']+1,step)]
                if a['highSide']=='left': ranges.reverse()
                labs=[f'{l}–{h}' if l!=h else str(l) for l,h in ranges]; c={s:sum(l<=v<=h for v in vs) for s,(l,h) in zip(labs,ranges)}
                item.update(mean=round(sum(vs)/len(vs),2),median=round((vs[(len(vs)-1)//2]+vs[len(vs)//2])/2,2),hist=scrub(c,labs))
            if k in SUB:
                item['subs']=[]
                for j,col in enumerate(SUB[k]):
                    v=[r[col] for r in rows if isinstance(r[col],(float,int))]; cnt=sum(q['a']==k and q.get('g')==j for q in Q)
                    if len(v)>=K: item['subs'].append({'name':a['groups'][j],'mean':round(sum(v)/len(v),2),'min':cnt,'max':cnt*5})
        out['axes'][k]=item
    for i,q in enumerate(Q):
        labels=[AX['gov']['kinds'][o[1]]['name'] for o in q['o']] if 'o' in q else list(range(1,6))
        c=collections.Counter(r['Q'+str(i+1)] for r in rows); d=scrub(c,labels); d['labels']=[o[0] for o in q['o']] if 'o' in q else M['LIKERT']; out['questions'].append(d)
    return out
w=load_workbook(sys.argv[1],read_only=True,data_only=True)
rows=[]; header=None
for s in w:
    s.reset_dimensions()
    for row in s.values:
        if not row or not any(x is not None for x in row): continue
        if row[0]=='時間': header=list(row); continue
        if header and isinstance(row[0],datetime.datetime): rows.append(dict(zip(header,row)))
    if rows: break
assert rows and len(Q)==57
# governance pair labels can be reordered; normalize exact same pair only.
for r in rows:
    v=r['教會治理']; r['教會治理']=next((l for l in GOV if set(l.split('＋'))==set(str(v).split('＋'))),v)
    r['教會類型']=ALIASES.get(r['教會類型'],r['教會類型'])
# count score mismatches against supplied quiz code, do not silently replace historical results
mismatch=collections.Counter()
for r in rows:
    for k,a in AX.items():
        if k=='gov': continue
        qs=[(i,q) for i,q in enumerate(Q) if q['a']==k]; vals=[r['Q'+str(i+1)] for i,q in qs]
        if all(v in (1,2,3,4,5) for v in vals):
            total=sum(6-v if q.get('r') else v for (_,q),v in zip(qs,vals)); z=next(z['name'] for z in a['zones'] if z['min']<=total<=z['max']); col,sc=AXCOL[k]
            if total!=r[sc] or z!=r[col]: mismatch[k]+=1
months=collections.Counter(r['時間'].strftime('%Y-%m') for r in rows)
D={'version':1,'n':len(rows),'start':min(r['時間'] for r in rows).date().isoformat(),'end':max(r['時間'] for r in rows).date().isoformat(),'threshold':K,'months':scrub(months,sorted(months)),'groups':{'all':{'整體樣本':stats(rows)},'church':{},'years':{}},'mismatch':dict(mismatch),'background':{}}
for key,col in [('church','教會類型'),('years','信主多久')]:
    g=collections.defaultdict(list)
    for r in rows:g[r[col] or '未填寫'].append(r)
    D['background'][key]=scrub({k:len(v) for k,v in g.items()},sorted(g,key=lambda k:-len(g[k])))
    for label,rs in sorted(g.items(),key=lambda kv:-len(kv[1])):
        if len(rs)>=K and label!='未填寫': D['groups'][key][label]=stats(rs)
    print(key,[(k,len(v)) for k,v in g.items()])
# V0.2: whole-sample two-axis aggregates and oriented Pearson correlations.
from itertools import combinations
numeric=[k for k in AX if k!='gov']
def position(k,v):
    a=AX[k]; x=(v-a['min'])/(a['max']-a['min'])
    return 100*(1-x if a['highSide']=='left' else x)
def pair_stats(x,y):
    vals=[(position(x,r[AXCOL[x][1]]),position(y,r[AXCOL[y][1]])) for r in rows if all(isinstance(r[AXCOL[k][1]],(int,float)) and AX[k]['min']<=r[AXCOL[k][1]]<=AX[k]['max'] for k in (x,y))]
    n=len(vals); counts=[0]*25
    for a,b in vals: counts[min(4,int(b/20))*5+min(4,int(a/20))]+=1
    cells=[round(100*c/n,1) if c>=K else None for c in counts]
    mx=sum(a for a,b in vals)/n;my=sum(b for a,b in vals)/n
    cross=sum((a-mx)*(b-my) for a,b in vals); denom=math.sqrt(sum((a-mx)**2 for a,b in vals)*sum((b-my)**2 for a,b in vals))
    return {'n':n,'cells':cells,'r':round(cross/denom,3) if denom else None}
D['version']=2
D['pairs']={x+'_'+y:pair_stats(x,y) for x,y in combinations(numeric,2)}
D['quartiles']={}
for k in numeric:
    vs=sorted(r[AXCOL[k][1]] for r in rows if isinstance(r[AXCOL[k][1]],(int,float)) and AX[k]['min']<=r[AXCOL[k][1]]<=AX[k]['max'])
    def quantile(p):
        i=(len(vs)-1)*p;lo=int(i);hi=min(lo+1,len(vs)-1);return round(vs[lo]+(i-lo)*(vs[hi]-vs[lo]),2)
    D['quartiles'][k]={'n':len(vs),'p25':quantile(.25),'p50':quantile(.5),'p75':quantile(.75)}

print('N',len(rows),'date',D['start'],D['end'],'mismatches',mismatch)
(P/'stats.json').write_text(json.dumps(D,ensure_ascii=False,separators=(',',':')))
# standalone preview and deployable index (all aggregate data inline)
if (P/'template.html').exists():
    (P/'index.html').write_text((P/'template.html').read_text().replace('__META__',json.dumps(M,ensure_ascii=False).replace('</','<\\/')).replace('__DATA__',json.dumps(D,ensure_ascii=False).replace('</','<\\/')))
