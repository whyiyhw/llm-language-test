import sys,json,os,re,subprocess,tempfile,time,concurrent.futures as cf
import gen
DIRECT=False
EMPTY=tempfile.mkdtemp()  # 空目录，避免读到项目文件
def ask(prompt,model='opus',timeout=300,think=True):
    env={k:v for k,v in os.environ.items() if k!='CLAUDECODE'}; env.update(BUTLER_DRIVE='1',CLAUDE_CODE_DISABLE_CLAUDE_MDS='1',CLAUDE_CODE_DISABLE_AUTO_MEMORY='1')
    if not think: env['MAX_THINKING_TOKENS']='0'
    cmd=['claude','-p','--model',model,'--effort','medium','--output-format','json','--restricted','--strict-mcp-config','--no-session-persistence','--tools','','--system-prompt','You are a helpful assistant.']
    t0=time.time()
    try: r=subprocess.run(cmd,input=prompt,capture_output=True,text=True,timeout=timeout,env=env,cwd=EMPTY)
    except subprocess.TimeoutExpired: return dict(err='timeout',sec=timeout)
    try: j=json.loads(r.stdout)
    except ValueError: return dict(err=(r.stderr or r.stdout)[:200],sec=time.time()-t0)
    u=j.get('usage') or {}
    return dict(err=j.get('result','')[:200] if j.get('is_error') else '',text=j.get('result') or '',out=u.get('output_tokens'),inp=(u.get('input_tokens')or 0)+(u.get('cache_creation_input_tokens')or 0)+(u.get('cache_read_input_tokens')or 0),sec=round(time.time()-t0,1),models=[m for m in j.get('modelUsage',{})])
def one(job):
    k,lv,seed,l,rep=job; t,a=gen.make(k,lv,seed); q=t[l]
    if DIRECT: q=q[:-len(gen.TAIL[l])]+gen.DIRECT[l]
    r=ask(q,think=not DIRECT); m=re.findall(r'ANSWER:\s*\**\s*\$?(-?[\d,]+(?:\.\d+)?)',r.get('text',''))
    got=float(m[-1].replace(',','')) if m else None
    return dict(kind=k,level=lv,seed=seed,lang=l,rep=rep,ans=a,got=got,ok=got==a,**r)
def runall(jobs,path,workers=10):
    done=[json.loads(l) for l in open(path)] if os.path.exists(path) else []
    have={(d['kind'],d['level'],str(d['seed']),d['lang'],d['rep']) for d in done if not d['err']}
    todo=[j for j in jobs if (j[0],j[1],str(j[2]),j[3],j[4]) not in have]; t0=time.time()
    with open(path,'a') as f, cf.ThreadPoolExecutor(workers) as ex:
        for x in cf.as_completed([ex.submit(one,j) for j in todo]): f.write(json.dumps(x.result(),ensure_ascii=False)+'\n'); f.flush()
    print('跑了',len(todo),'用时',round(time.time()-t0))

def table(path,by):
    import collections; D=collections.defaultdict(list)
    for l in open(path):
        d=json.loads(l)
        if not d['err']: D[tuple(d[b] for b in by)].append(d)
    for k in sorted(D): v=D[k]; print(k,f"{sum(x['ok'] for x in v)}/{len(v)}",'out中位',sorted(x['out'] for x in v)[len(v)//2],'秒中位',sorted(x['sec'] for x in v)[len(v)//2],'没给出数字',sum(x['got'] is None for x in v))
    print('出错',sum(bool(json.loads(l)['err']) for l in open(path)))
