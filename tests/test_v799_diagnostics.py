
from diagnostics_v799 import run_diagnostics,support_bundle
import zipfile
def test_diagnostics_and_private_bundle(tmp_path):
 checks=run_diagnostics(tmp_path); assert any(c.name=='Python' and c.status=='pass' for c in checks)
 p=support_bundle(tmp_path/'support.zip',checks); assert p.exists()
 with zipfile.ZipFile(p) as z:
  names=z.namelist(); assert 'diagnostics.json' in names and 'privacy.txt' in names
