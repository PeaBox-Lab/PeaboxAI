from __future__ import annotations
import json
import re
from difflib import SequenceMatcher
from knowledge_intelligence import fingerprint
from storage import connect, now

def normalize(text): return re.sub(r'\s+',' ',(text or '').strip().lower())
def similarity(a,b):
 a,b=normalize(a),normalize(b)
 if not a or not b:return 0.0
 if a==b:return 1.0
 return SequenceMatcher(None,a,b,autojunk=False).ratio()
def duplicate_clusters(docs,near_threshold=.92):
 docs=list(docs or []);used=set();clusters=[]
 for i,a in enumerate(docs):
  if i in used:continue
  group=[dict(a,similarity=1.0,duplicate_type='canonical')];used.add(i)
  ah=fingerprint(a.get('content') or '')
  for j in range(i+1,len(docs)):
   if j in used:continue
   b=docs[j];bh=fingerprint(b.get('content') or '')
   score=1.0 if ah==bh else similarity(a.get('content'),b.get('content'))
   if score>=near_threshold:
    group.append(dict(b,similarity=score,duplicate_type='exact' if score==1 else 'near'));used.add(j)
  if len(group)>1:clusters.append(group)
 return clusters
def metadata(doc,catalog=None):
 content=doc.get('content') or '';cat=catalog or {}
 return {'id':doc.get('id'),'name':doc.get('name',''),'characters':len(content),'fingerprint':fingerprint(content),'status':cat.get('status','new'),'indexed_at':cat.get('indexed_at'),'source_type':doc.get('source_type') or 'knowledge','source_uri':doc.get('source_uri') or '','modified_at':doc.get('modified_at') or ''}
def stale_ids(docs,catalog_by_id):
 out=[]
 for d in docs:
  cat=catalog_by_id.get(d.get('id'))
  if not cat or cat.get('content_hash')!=fingerprint(d.get('content') or ''):out.append(d.get('id'))
 return out


def shingles(text,size=3):
 words=normalize(text).split();return {tuple(words[i:i+size]) for i in range(max(len(words)-size+1,0))}
def blocked_candidate_pairs(docs,min_shared=2):
 docs=list(docs or []);index={};pairs=set()
 for i,d in enumerate(docs):
  toks=sorted(set(normalize(d.get('content') or '').split()))
  keys=set(toks[:12])
  for key in keys:
   for j in index.get(key,[]):
    pairs.add((j,i))
   index.setdefault(key,[]).append(i)
 return sorted(pairs)
def duplicate_clusters_blocked(docs,near_threshold=.92):
 docs=list(docs or []);parents=list(range(len(docs)))
 def find(x):
  while parents[x]!=x: parents[x]=parents[parents[x]];x=parents[x]
  return x
 def union(a,b):
  a,b=find(a),find(b)
  if a!=b:parents[b]=a
 hashes={}
 for i,d in enumerate(docs):hashes.setdefault(fingerprint(d.get('content') or ''),[]).append(i)
 for ids in hashes.values():
  for j in ids[1:]:union(ids[0],j)
 exact_pairs={(min(a,b),max(a,b)) for ids in hashes.values() for a in ids for b in ids if a<b}
 for i,j in blocked_candidate_pairs(docs):
  if (i,j) in exact_pairs:continue
  if similarity(docs[i].get('content'),docs[j].get('content'))>=near_threshold:union(i,j)
 groups={}
 for i in range(len(docs)):groups.setdefault(find(i),[]).append(i)
 out=[]
 for ids in groups.values():
  if len(ids)<2:continue
  base=ids[0];g=[dict(docs[base],similarity=1.0,duplicate_type='canonical')]
  for j in ids[1:]:
   score=1.0 if fingerprint(docs[base].get('content') or '')==fingerprint(docs[j].get('content') or '') else similarity(docs[base].get('content'),docs[j].get('content'))
   g.append(dict(docs[j],similarity=score,duplicate_type='exact' if score==1 else 'near'))
  out.append(g)
 return out
def paginate(items,page=1,page_size=50):
 items=list(items or []);page_size=max(int(page_size),1);pages=max((len(items)+page_size-1)//page_size,1);page=min(max(int(page),1),pages);start=(page-1)*page_size
 return items[start:start+page_size],{'page':page,'page_size':page_size,'pages':pages,'total':len(items),'start':start+1 if items else 0,'end':min(start+page_size,len(items))}
def duplicate_resolution_plan(group,canonical_id):
 ids=[x.get('id') for x in group];
 if canonical_id not in ids:raise ValueError('Canonical document must belong to the duplicate group')
 return {'canonical_id':canonical_id,'duplicate_ids':[x for x in ids if x!=canonical_id],'count':max(len(ids)-1,0)}


# --- Archived duplicate restore (v7.18.0) -----------------------------------

_ARCHIVE_DDL = """CREATE TABLE IF NOT EXISTS knowledge_archive_v7151(
 id INTEGER PRIMARY KEY AUTOINCREMENT, original_knowledge_id INTEGER NOT NULL,
 workspace_id INTEGER NOT NULL, name TEXT NOT NULL, content TEXT NOT NULL,
 reason TEXT NOT NULL, archived_at TEXT NOT NULL)"""


def _ensure_archive():
    with connect() as c:
        c.execute(_ARCHIVE_DDL)


def _table_exists(c, name):
    return c.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def list_archived(workspace_id):
    _ensure_archive()
    with connect() as c:
        rows = c.execute(
            "SELECT * FROM knowledge_archive_v7151 WHERE workspace_id=? ORDER BY id DESC",
            (workspace_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def restore_archived(archive_id):
    """Restore one archived duplicate as a new Knowledge document.

    The restored document gets a fresh knowledge id (the original id may have
    been reused), its v7.15 source metadata is copied when present, a 'new'
    catalog row is seeded when the catalog table exists, the archive row is
    consumed, and the restore is written to the workflow log when present.
    Returns the new knowledge id.
    """
    _ensure_archive()
    stamp = now()
    with connect() as c:
        row = c.execute("SELECT * FROM knowledge_archive_v7151 WHERE id=?", (archive_id,)).fetchone()
        if not row:
            raise ValueError("Archived document not found.")
        arch = dict(row)
        cur = c.execute(
            "INSERT INTO knowledge(workspace_id,name,content) VALUES(?,?,?)",
            (arch["workspace_id"], arch["name"], arch["content"]),
        )
        new_id = cur.lastrowid
        if _table_exists(c, "knowledge_source_metadata_v715"):
            meta = c.execute(
                "SELECT * FROM knowledge_source_metadata_v715 WHERE knowledge_id=?",
                (arch["original_knowledge_id"],),
            ).fetchone()
            if meta:
                m = dict(meta)
                c.execute(
                    """INSERT INTO knowledge_source_metadata_v715
                       (knowledge_id,source_type,source_uri,file_size,mime_type,modified_at,tags_json,updated_at)
                       VALUES(?,?,?,?,?,?,?,?)
                       ON CONFLICT(knowledge_id) DO NOTHING""",
                    (new_id, m.get("source_type") or "knowledge", m.get("source_uri"),
                     m.get("file_size"), m.get("mime_type"), m.get("modified_at"),
                     m.get("tags_json") or "[]", stamp),
                )
        if _table_exists(c, "knowledge_catalog_v712"):
            c.execute(
                """INSERT INTO knowledge_catalog_v712
                   (knowledge_id,workspace_id,content_hash,status,indexed_at,created_at,updated_at)
                   VALUES(?,?,?,?,NULL,?,?)
                   ON CONFLICT(knowledge_id) DO NOTHING""",
                (new_id, arch["workspace_id"], fingerprint(arch["content"]), "new", stamp, stamp),
            )
        if _table_exists(c, "knowledge_workflow_log_v715"):
            c.execute(
                "INSERT INTO knowledge_workflow_log_v715(workspace_id,knowledge_id,action,details_json,created_at) VALUES(?,?,?,?,?)",
                (arch["workspace_id"], new_id, "restore_archived",
                 json.dumps({"archive_id": arch["id"],
                             "original_knowledge_id": arch["original_knowledge_id"]}), stamp),
            )
        c.execute("DELETE FROM knowledge_archive_v7151 WHERE id=?", (archive_id,))
    return new_id


# --- Embedding-backed duplicate candidates (v7.18.0) -------------------------

def embedding_candidate_pairs(vectors_by_doc, threshold=0.85):
    """Cosine-similar document pairs from precomputed vectors.

    ``vectors_by_doc`` maps a document id to its embedding (list of floats).
    Returns [(id_a, id_b, score), ...] sorted by score desc, id_a < id_b
    (string order), for pairs at or above ``threshold``. Pure/offline.
    """
    from embeddings_v792 import cosine

    items = [(k, v) for k, v in (vectors_by_doc or {}).items() if v]
    pairs = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            score = cosine(items[i][1], items[j][1])
            if score >= threshold:
                a, b = sorted((str(items[i][0]), str(items[j][0])))
                pairs.append((a, b, round(float(score), 4)))
    return sorted(pairs, key=lambda p: (-p[2], p[0], p[1]))


def duplicate_clusters_with_embeddings(docs, vectors_by_doc=None, near_threshold=.92, embed_threshold=.85):
    """Lexical clusters (blocked, v7.15.1) unioned with embedding-similar pairs.

    Embedding-only members are typed ``"embedding"`` with the cosine score as
    similarity, so paraphrases sharing little vocabulary — missed by lexical
    blocking — still group. Canonical member stays first in document order.
    """
    docs = list(docs or [])
    clusters = duplicate_clusters_blocked(docs, near_threshold)
    if not vectors_by_doc:
        return clusters
    pairs = embedding_candidate_pairs(vectors_by_doc, embed_threshold)
    if not pairs:
        return clusters

    index_by_id = {str(d.get("id")): i for i, d in enumerate(docs)}
    parents = list(range(len(docs)))

    def find(x):
        while parents[x] != x:
            parents[x] = parents[parents[x]]
            x = parents[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parents[rb] = ra

    for group in clusters:
        idxs = [index_by_id[str(x.get("id"))] for x in group if str(x.get("id")) in index_by_id]
        for other in idxs[1:]:
            union(idxs[0], other)
    pair_scores = {}
    for a, b, score in pairs:
        if a in index_by_id and b in index_by_id:
            union(index_by_id[a], index_by_id[b])
            pair_scores[(a, b)] = score

    groups = {}
    for i in range(len(docs)):
        groups.setdefault(find(i), []).append(i)

    out = []
    for idxs in groups.values():
        if len(idxs) < 2:
            continue
        idxs.sort()
        base = docs[idxs[0]]
        base_fp = fingerprint(base.get("content") or "")
        group = [dict(base, similarity=1.0, duplicate_type="canonical")]
        for j in idxs[1:]:
            doc = docs[j]
            if fingerprint(doc.get("content") or "") == base_fp:
                group.append(dict(doc, similarity=1.0, duplicate_type="exact"))
                continue
            text_sim = similarity(base.get("content"), doc.get("content"))
            if text_sim >= near_threshold:
                group.append(dict(doc, similarity=text_sim, duplicate_type="near"))
            else:
                key = tuple(sorted((str(base.get("id")), str(doc.get("id")))))
                group.append(dict(doc, similarity=pair_scores.get(key, text_sim),
                                  duplicate_type="embedding"))
        out.append(group)
    return out


def document_vectors(workspace_id, provider, model):
    """Average chunk embeddings per Knowledge document: {knowledge_id: vector}.

    Reads ``knowledge_embeddings`` (v7.9.2 store) and joins on source name.
    Returns {} when the store/provider/model has no vectors yet.
    """
    with connect() as c:
        if not _table_exists(c, "knowledge_embeddings"):
            return {}
        emb_rows = c.execute(
            "SELECT source_name,embedding_json FROM knowledge_embeddings WHERE workspace_id=? AND embedding_provider=? AND embedding_model=?",
            (workspace_id, provider, model),
        ).fetchall()
        doc_rows = c.execute(
            "SELECT id,name FROM knowledge WHERE workspace_id=?", (workspace_id,)
        ).fetchall()
    sums, counts = {}, {}
    for r in emb_rows:
        try:
            vec = json.loads(r["embedding_json"])
        except (TypeError, ValueError):
            continue
        if not vec:
            continue
        acc = sums.setdefault(r["source_name"], [0.0] * len(vec))
        if len(acc) != len(vec):
            continue
        for i, value in enumerate(vec):
            acc[i] += float(value)
        counts[r["source_name"]] = counts.get(r["source_name"], 0) + 1
    averages = {name: [v / counts[name] for v in acc] for name, acc in sums.items() if counts.get(name)}
    return {d["id"]: averages[d["name"]] for d in doc_rows if d["name"] in averages}
