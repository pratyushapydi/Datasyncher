# DataSyncer
Simple multithreaded file sync CLI with a SQLite index for metadata.

## Features
- Index directory files (SHA1 + mtime) to a local sqlite DB
- Multithreaded copy for faster sync
- CLI usage for index and sync

## Run
```bash
python datasyncer.py --index /path/to/dir
python datasyncer.py --sync /path/src /path/dst
```
