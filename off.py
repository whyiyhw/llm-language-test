# 样本：3 种关思考的方式 × 2 题 = 6 次 Opus 5.6；累计 130 次
import subprocess,json,os,tempfile,gen,concurrent.futures as cf
V={'关思考设置':(['--effort','medium','--settings','{"alwaysThinkingEnabled":false}'],{}),'low':(['--effort','low'],{'MAX_THINKING_TOKENS':'0'}),'low+设置+env':(['--effort','low','--settings','{"alwaysThinkingEnabled":false}'],{'MAX_THINKING_TOKENS':'0','CLAUDE_CODE_DISABLE_THINKING':'1'})}
def f(a):
    v,(k,l,s)=a; x,e=V[v]; t,ans=gen.make(k,l,s); q=t['en'][:-len(gen.TAIL['en'])]+gen.DIRECT['en']
    env={k2:v2 for k2,v2 in os.environ.items() if k2!='CLAUDECODE'}; env.update(BUTLER_DRIVE='1',CLAUDE_CODE_DISABLE_CLAUDE_MDS='1',**e)
    r=subprocess.run(['claude','-p','--model','opus',*x,'--output-format','stream-json','--verbose','--restricted','--strict-mcp-config','--no-session-persistence','--tools','','--system-prompt','You are a helpful assistant.'],input=q,capture_output=True,text=True,timeout=100,env=env,cwd=tempfile.mkdtemp())
    ev=[json.loads(z) for z in r.stdout.splitlines() if z.startswith('{')]; res=[z for z in ev if z['type']=='result'][-1]
    return v,k,l,'块',[b['type'] for z in ev if z['type']=='assistant' for b in z['message']['content']],'out',res['usage']['output_tokens'],'思考token',res['modelUsage'].get('claude-opus-5-6',{}).get('thinkingTokens'),res['result'][:60],'答案',ans
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(f,[(v,q) for v in V for q in(('ledger',9,'a0'),('plan',6,'a0'))]): print(*r)
