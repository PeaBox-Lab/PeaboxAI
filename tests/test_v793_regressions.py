
from pathlib import Path
import sqlite3,tempfile
from contextlib import closing

def test_sqlite_file_can_be_deleted_after_close():
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/'x.db'
  with closing(sqlite3.connect(p)) as c:c.execute('create table x(a)');c.commit()
  p.unlink()
  assert not p.exists()

def test_bootstrap_module_available():
 import bootstrap
 assert callable(bootstrap.initialise_database)
