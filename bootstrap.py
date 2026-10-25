
from __future__ import annotations
import importlib

def initialise_database():
    storage=importlib.import_module('storage')
    ordered=['init_db','init_v7','init_v72','init_v74','init_v75','init_v76']
    executed=[];missing=[]
    for name in ordered:
        fn=getattr(storage,name,None)
        if callable(fn):fn();executed.append(name)
        else:missing.append(name)
    from reliability import migrate
    migrate();executed.append('migrate')
    return {'executed':executed,'missing':missing,'storage_path':getattr(storage,'__file__','unknown')}
