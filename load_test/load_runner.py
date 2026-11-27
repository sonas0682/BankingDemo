import argparse, asyncio, csv, json, random, statistics, time
from collections import Counter
from pathlib import Path
import httpx

ROOT=Path(__file__).resolve().parents[1]
def password(i): return f'Password{i:03d}!'
async def run_one(client, n, rng, incident):
    roll=rng.random(); i=rng.randint(1,150); username=f'user{i:03d}'; payload={'username':username,'password':password(i)}
    if roll < .10: payload['password']='NotThePassword!'
    elif roll < .15: payload['username']=f'unknown{n:04d}'
    elif roll < .20: payload['username']=f'user{rng.randint(111,125):03d}'
    elif roll < .23: payload['username']=f'user{rng.randint(126,135):03d}'
    elif roll < .255: payload['inject_db_error']=True
    elif incident and .255 <= roll < .33: payload['incident_mode']=True
    start=time.perf_counter()
    try:
        r=await client.post('/api/login',json=payload)
    except httpx.RequestError as exc:
        return {'request_number':n,'username':payload['username'],'status':599,'latency_ms':round((time.perf_counter()-start)*1000,2),'correlation_id':'','session_id':'','transport_error':type(exc).__name__}
    ms=round((time.perf_counter()-start)*1000,2)
    row={'request_number':n,'username':payload['username'],'status':r.status_code,'latency_ms':ms,'correlation_id':r.headers.get('X-Correlation-ID',''),'session_id':''}
    if r.status_code==200:
        row['session_id']=r.json()['session_id']
        d=await client.get('/api/dashboard',headers={'X-Session-ID':row['session_id']}); row['dashboard_status']=d.status_code
    return row
async def main(args):
    rng=random.Random(args.seed); sem=asyncio.Semaphore(args.concurrency)
    async with httpx.AsyncClient(base_url=args.url,timeout=60) as client:
        async def guarded(n):
            async with sem: return await run_one(client,n,rng,args.incident_mode)
        rows=await asyncio.gather(*(guarded(n) for n in range(1,args.sessions+1)))
    out=ROOT/'runs'/args.output; out.mkdir(parents=True,exist_ok=True)
    with (out/'requests.csv').open('w',newline='',encoding='utf-8') as f: w=csv.DictWriter(f,fieldnames=sorted({k for r in rows for k in r})); w.writeheader(); w.writerows(rows)
    statuses=Counter(r['status'] for r in rows); lat=[r['latency_ms'] for r in rows]
    summary={'total_requests':len(rows),'successful_logins':statuses[200],'http_status_distribution':dict(statuses),'average_latency_ms':round(statistics.mean(lat),2),'p95_latency_ms':round(sorted(lat)[int(len(lat)*.95)-1],2),'p99_latency_ms':round(sorted(lat)[int(len(lat)*.99)-1],2),'seed':args.seed,'incident_mode':args.incident_mode}
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    with (out/'error_summary.csv').open('w',newline='',encoding='utf-8') as f: w=csv.writer(f);w.writerow(['http_status','count']);w.writerows(sorted(statuses.items()))
    with (out/'latency_summary.csv').open('w',newline='',encoding='utf-8') as f: w=csv.writer(f);w.writerow(['average_ms','p95_ms','p99_ms']);w.writerow([summary['average_latency_ms'],summary['p95_latency_ms'],summary['p99_latency_ms']])
    with (out/'sessions.csv').open('w',newline='',encoding='utf-8') as f: w=csv.DictWriter(f,fieldnames=['username','session_id','correlation_id']);w.writeheader();w.writerows({k:r[k] for k in w.fieldnames} for r in rows if r['session_id'])
    with (out/'users_affected.csv').open('w',newline='',encoding='utf-8') as f: w=csv.writer(f);w.writerow(['username','status']);w.writerows((r['username'],r['status']) for r in rows if r['status']>=500)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8000');p.add_argument('--users',type=int,default=150);p.add_argument('--sessions',type=int,default=2500);p.add_argument('--concurrency',type=int,default=40);p.add_argument('--seed',type=int,default=42);p.add_argument('--incident-mode',action='store_true');p.add_argument('--output',default='before_fix');asyncio.run(main(p.parse_args()))
