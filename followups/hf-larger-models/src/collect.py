"""Reassemble SHA256-checked artifacts from complete HF job logs; stdlib only."""
import argparse, base64, hashlib, json, re, zlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


def collect(text):
 manifests, chunks = {}, {}
 for line in text.splitlines():
  match = re.search(r'AEO_(FILE|CHUNK) (\{.*\})', line)
  if not match:
   continue
  kind, obj = match[1], json.loads(match[2])
  path = obj['path']
  # Only the declared public result subtree can be reconstructed.
  relative = Path(path)
  assert not relative.is_absolute() and '..' not in relative.parts and relative.parts[0] == 'results'
  if kind == 'FILE':
   manifests[path] = obj
   chunks[path] = {}
  else:
   assert path in manifests, 'Missing manifest; fetch more logs'
   i = obj['i']
   assert i not in chunks[path], 'Duplicated chunk'
   chunks[path][i] = obj['data']
 decoded = {}
 for path, m in manifests.items():
  assert set(chunks[path]) == set(range(m['chunks'])), (path, 'Incomplete output')
  raw = zlib.decompress(base64.b64decode(''.join(chunks[path][i] for i in range(m['chunks'])), validate=True))
  assert len(raw) == m['bytes'] and hashlib.sha256(raw).hexdigest() == m['sha256'], (path, 'Hash mismatch')
  decoded[path] = raw
 return decoded


if __name__ == '__main__':
 ap = argparse.ArgumentParser()
 ap.add_argument('logfile', type=Path)
 args = ap.parse_args()
 data = collect(args.logfile.read_text())
 assert data, 'No result chunks found'
 for path, raw in data.items():
  target = ROOT / path
  assert not target.exists() or target.read_bytes() == raw, 'Refusing changed result overwrite'
  target.parent.mkdir(exist_ok=True, parents=True)
  target.write_bytes(raw)
 print(json.dumps({'collected_files': sorted(data), 'complete_marker': 'AEO_DONE' in args.logfile.read_text()}))
