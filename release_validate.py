
from pathlib import Path
import compileall,zipfile,sys
ROOT=Path(__file__).resolve().parent
required=['app.py','providers.py','storage.py','navigation.py','reliability.py','README.md','CHANGELOG.md','VERSION_HISTORY.md','USER_GUIDE.md','ROADMAP.md']
missing=[x for x in required if not (ROOT/x).exists()]
if missing: raise SystemExit('Missing required files: '+', '.join(missing))
if not compileall.compile_dir(str(ROOT),quiet=1): raise SystemExit('Compile failed')
print('Release validation passed:',len(required),'required assets present; Python compilation passed.')
