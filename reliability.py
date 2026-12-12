
from __future__ import annotations
import hashlib,json,logging,sqlite3,tempfile,zipfile
from logging.handlers import RotatingFileHandler
from pathlib import Path
from storage import APP_DIR,DB_PATH,CONFIG_PATH,connect,now
from version import VERSION  # single-source (v7.19.0); re-exported for compatibility
MIGRATIONS=Path(__file__).parent/'migrations';LOG_DIR=APP_DIR/'logs';LOG_DIR.mkdir(exist_ok=True)
def logger():
 l=logging.getLogger('peabox')
 if not l.handlers:
  h=RotatingFileHandler(LOG_DIR/'peabox.log',maxBytes=2_000_000,backupCount=5,encoding='utf-8');h.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(message)s'));l.addHandler(h);l.setLevel(logging.INFO)
 return l
def migrate():
 with connect() as c:
  c.execute('CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY,name TEXT NOT NULL,applied_at TEXT NOT NULL)')
  applied={r[0] for r in c.execute('SELECT version FROM schema_migrations')}
  for path in sorted(MIGRATIONS.glob('*.sql')):
   v=int(path.name.split('_',1)[0])
   if v in applied:continue
   c.executescript(path.read_text('utf-8'));c.execute('INSERT INTO schema_migrations VALUES(?,?,?)',(v,path.name,now()));logger().info('migration_applied version=%s name=%s',v,path.name)
def schema_version():
 with connect() as c:
  r=c.execute('SELECT max(version) FROM schema_migrations').fetchone();return r[0] or 0
def db_integrity(path=DB_PATH):
 c=sqlite3.connect(path)
 try:return c.execute('PRAGMA integrity_check').fetchone()[0]
 finally:c.close()
def sha256(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def _snapshot_database(path):
 src=sqlite3.connect(DB_PATH);dest=sqlite3.connect(path)
 try:src.backup(dest);dest.commit()
 finally:
  dest.close();src.close()
def create_backup(target):
 target=Path(target);target.parent.mkdir(parents=True,exist_ok=True)
 fd,tmp_name=tempfile.mkstemp(prefix='peabox-backup-',suffix='.db');__import__('os').close(fd);snap=Path(tmp_name)
 try:
  _snapshot_database(snap)
  if db_integrity(snap)!='ok':raise RuntimeError('Snapshot integrity check failed')
  manifest={'peabox_version':VERSION,'schema_version':schema_version(),'created_at':now(),'database_sha256':sha256(snap),'files':['workbench.db']+(['config.json'] if CONFIG_PATH.exists() else [])}
  with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
   z.write(snap,'workbench.db')
   if CONFIG_PATH.exists():z.write(CONFIG_PATH,'config.json')
   z.writestr('manifest.json',json.dumps(manifest,indent=2))
  return manifest
 finally:
  for attempt in range(5):
   try:snap.unlink(missing_ok=True);break
   except PermissionError:
    __import__('time').sleep(0.15*(attempt+1))
def validate_backup(raw):
 fd,zname=tempfile.mkstemp(prefix='peabox-validate-',suffix='.zip');__import__('os').close(fd);zpath=Path(zname)
 fd,dbname=tempfile.mkstemp(prefix='peabox-validate-',suffix='.db');__import__('os').close(fd);db=Path(dbname)
 try:
  zpath.write_bytes(raw)
  with zipfile.ZipFile(zpath) as z:
   names=set(z.namelist());allowed={'workbench.db','config.json','manifest.json'}
   if not names<=allowed or not {'workbench.db','manifest.json'}<=names:raise ValueError('Unexpected or missing backup members')
   manifest=json.loads(z.read('manifest.json'));db.write_bytes(z.read('workbench.db'))
  if sha256(db)!=manifest.get('database_sha256'):raise ValueError('Database checksum mismatch')
  if db_integrity(db)!='ok':raise ValueError('Database integrity check failed')
  return manifest
 finally:
  for path in (db,zpath):
   for attempt in range(5):
    try:path.unlink(missing_ok=True);break
    except PermissionError:__import__('time').sleep(0.15*(attempt+1))
def restore_backup(raw):
 validate_backup(raw);pre=APP_DIR/'pre_restore_backup.zip';create_backup(pre)
 with zipfile.ZipFile(__import__('io').BytesIO(raw)) as z:
  db_bytes=z.read('workbench.db');config_bytes=z.read('config.json') if 'config.json' in z.namelist() else None
 DB_PATH.write_bytes(db_bytes)
 # WAL sidecars from the pre-restore database must not be replayed onto the
 # restored file (v7.16.0 storage hardening).
 for suffix in ('-wal', '-shm'):
  sidecar=DB_PATH.with_name(DB_PATH.name+suffix)
  try: sidecar.unlink(missing_ok=True)
  except OSError: pass
 if config_bytes is not None:CONFIG_PATH.write_bytes(config_bytes)
 logger().warning('backup_restored pre_restore=%s',pre);return pre
