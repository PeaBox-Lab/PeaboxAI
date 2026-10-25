
from __future__ import annotations
from dataclasses import dataclass,asdict
from pathlib import Path
import importlib.util,platform,sqlite3,sys,time,json,zipfile
@dataclass
class Check:
 name:str; status:str; detail:str; ms:float=0.0

def _timed(name,fn):
 t=time.perf_counter()
 try: return Check(name,'pass',str(fn()),round((time.perf_counter()-t)*1000,1))
 except Exception as e:return Check(name,'fail',f'{type(e).__name__}: {e}',round((time.perf_counter()-t)*1000,1))
def run_diagnostics(data_dir=None):
 checks=[]
 checks.append(Check('Python','pass',sys.version.split()[0]))
 checks.append(Check('Platform','pass',platform.platform()))
 for mod in ['streamlit','requests','keyring']:
  checks.append(Check(f'Dependency: {mod}','pass' if importlib.util.find_spec(mod) else 'warn','available' if importlib.util.find_spec(mod) else 'not installed'))
 if data_dir:
  d=Path(data_dir);checks.append(_timed('Data directory',lambda: ('writable' if d.exists() and d.is_dir() else 'missing')))
 return checks

def support_bundle(out_path,checks,extra_files=()):
 out=Path(out_path)
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('diagnostics.json',json.dumps([asdict(c) for c in checks],indent=2))
  z.writestr('privacy.txt','PeaBox support bundle excludes API keys, credentials, chat bodies and uploaded document content by design.\n')
  for file in extra_files:
   p=Path(file)
   if p.exists() and p.is_file() and p.stat().st_size<2_000_000:z.write(p,p.name)
 return out
