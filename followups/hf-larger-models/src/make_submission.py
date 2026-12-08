"""Prepare reviewable MCP arguments; does not submit or run a cloud job."""
import argparse, hashlib, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


def main():
 ap = argparse.ArgumentParser()
 ap.add_argument('--commit', required=True)
 ap.add_argument('--output', required=True, type=Path)
 args = ap.parse_args()
 assert re.fullmatch('[0-9a-f]{40}', args.commit)
 digest = hashlib.sha256((ROOT / 'FREEZE.json').read_bytes()).hexdigest()
 base = 'https://raw.githubusercontent.com/jorgy72/architecture-of-emergence/' + args.commit + '/followups/hf-larger-models/'
 script = '''from pathlib import Path
from urllib.request import Request, urlopen
import hashlib,json,subprocess,sys
base=BASE_URL
root=Path('/tmp/architecture-emergence-hf')
root.mkdir(exist_ok=True)
def get(name):
 with urlopen(Request(base+name,headers={'User-Agent':'emergence-followup-runner'}),timeout=60) as response:return response.read()
raw=get('FREEZE.json')
assert hashlib.sha256(raw).hexdigest()==FREEZE_DIGEST,'Public freeze hash mismatch'
(root/'FREEZE.json').write_bytes(raw)
manifest=json.loads(raw)
for name,digest in manifest['files'].items():
 path=Path(name)
 assert not path.is_absolute() and '..' not in path.parts
 data=get(name)
 assert hashlib.sha256(data).hexdigest()==digest,name
 target=root/path
 target.parent.mkdir(exist_ok=True,parents=True)
 target.write_bytes(data)
(root/'results').mkdir(exist_ok=True)
subprocess.run([sys.executable,str(root/'src/verify.py')],cwd=root,check=True)
subprocess.run([sys.executable,str(root/'src/cloud_run.py')],cwd=root,check=True)
'''.replace('BASE_URL', repr(base)).replace('FREEZE_DIGEST', repr(digest))
 deps = [s for s in (ROOT / 'requirements.txt').read_text().splitlines() if s]
 payload = {'operation': 'uv', 'args': {'namespace': 'Jorgy72', 'name': 'emergence-larger-models-20261208', 'script': script, 'with_deps': deps, 'python': '3.11', 'flavor': 'l4x1', 'timeout': '30m', 'scheduling_timeout': '5m', 'detach': True, 'env': {'HF_HUB_DISABLE_PROGRESS_BARS': '1', 'HF_HUB_DISABLE_IMPLICIT_TOKEN': '1', 'TOKENIZERS_PARALLELISM': 'false'}}}
 args.output.parent.mkdir(exist_ok=True, parents=True)
 args.output.write_text(json.dumps(payload, indent=2) + '\n')
 print(json.dumps({'prepared_only': True, 'commit': args.commit, 'freeze_sha256': digest, 'flavor': 'l4x1', 'timeout': '30m', 'required_spending_approval_USD': .50, 'secrets': False}))


if __name__ == '__main__':
 main()
