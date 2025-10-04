import os, sqlite3, hashlib, threading, queue, shutil
from pathlib import Path

DB = 'datasyncer.db'

def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS files (path TEXT PRIMARY KEY, mtime REAL, sha1 TEXT)''')
    conn.commit()
    conn.close()

def sha1(filepath):
    h = hashlib.sha1()
    with open(filepath,'rb') as f:
        while True:
            chunk = f.read(8192)
            if not chunk: break
            h.update(chunk)
    return h.hexdigest()

def index_dir(root):
    init_db()
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    for p in Path(root).rglob('*'):
        if p.is_file():
            s = sha1(p)
            cur.execute("INSERT OR REPLACE INTO files (path, mtime, sha1) VALUES (?,?,?)", (str(p), p.stat().st_mtime, s))
    conn.commit()
    conn.close()

def sync(src, dst, threads=4):
    q = queue.Queue()
    for p in Path(src).rglob('*'):
        if p.is_file():
            q.put(p)
    def worker():
        while not q.empty():
            p = q.get()
            rel = p.relative_to(src)
            destp = Path(dst) / rel
            destp.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, destp)
            q.task_done()
    ts = []
    for _ in range(threads):
        t = threading.Thread(target=worker)
        t.start()
        ts.append(t)
    q.join()
    for t in ts: t.join()

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--index', help='Index a directory', default=None)
    parser.add_argument('--sync', help='sync src dst', nargs=2)
    args = parser.parse_args()
    if args.index:
        index_dir(args.index)
        print('Indexed', args.index)
    if args.sync:
        sync(args.sync[0], args.sync[1])
        print('Sync completed')
