"""Sampled resource monitor; sequential lifecycles, never remote compute."""
import json,os,signal,subprocess,sys,time
from pathlib import Path
import psutil
ROOT=Path(__file__).resolve().parents[1]

def main():
 records=[]
 for name,gate in [('smol',1.25),('qwen',2.25)]:
  available=psutil.virtual_memory().available;rec={'model':name,'available_before_bytes':available,'gate_GiB':gate}
  if available<gate*1024**3:
   rec.update(status='resource_gate_not_run');records.append(rec);(ROOT/'results/lifecycle.json').write_text(json.dumps(records,indent=2)+'\n');print(rec,flush=True);continue
  started=time.time();log=ROOT/f'logs/{name}.log';log.parent.mkdir(exist_ok=True)
  with log.open('x') as f:
   p=subprocess.Popen([sys.executable,str(ROOT/'src/run_model.py'),name],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
   proc=psutil.Process(p.pid);identity=proc.create_time();maxrss=0;minavail=available;stop=None
   while p.poll() is None:
    try:rss=proc.memory_info().rss
    except psutil.NoSuchProcess:break
    avail=psutil.virtual_memory().available;maxrss=max(maxrss,rss);minavail=min(minavail,avail)
    if time.time()-started>600:stop='wall_cap'
    elif rss>3*1024**3:stop='rss_cap'
    elif avail<256*1024**2:stop='available_memory_floor'
    elif psutil.disk_usage(ROOT).free<8*1024**3:stop='disk_floor'
    if stop:
     if proc.is_running() and proc.create_time()==identity:p.terminate()
     try:p.wait(timeout=10)
     except subprocess.TimeoutExpired:
      if proc.is_running() and proc.create_time()==identity:p.kill()
      p.wait(timeout=10)
     break
    time.sleep(.5)
   code=p.wait()
  rec.update(status='completed' if code==0 else 'stopped_or_failed',exit_code=code,stop_reason=stop,elapsed_seconds=time.time()-started,max_sampled_cpu_rss_bytes=maxrss,min_sampled_available_bytes=minavail)
  records.append(rec);(ROOT/'results/lifecycle.json').write_text(json.dumps(records,indent=2)+'\n');print(rec,flush=True)
  if code!=0:break
 print('All owned model processes exited',flush=True)

if __name__=='__main__':main()
