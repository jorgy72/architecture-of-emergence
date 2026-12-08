"""No-model preflight: exhaustive small statistics and artifact corruption controls."""
import ast, contextlib, hashlib, importlib.util, io, itertools, json, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


def module(name):
 spec = importlib.util.spec_from_file_location('aeo_' + name, ROOT / f'src/{name}.py')
 mod = importlib.util.module_from_spec(spec)
 spec.loader.exec_module(mod)
 return mod


def main():
 for p in (ROOT / 'src').glob('*.py'):
  ast.parse(p.read_text())
 analysis, runner, collector = [module(x) for x in ['analyze', 'cloud_run', 'collect']]
 comparisons = 0
 for values in itertools.product([-1, -.5, 0, .5, 1], repeat=4):
  threshold = abs(sum(values))
  exact = sum(abs(sum(s * v for s, v in zip(signs, values))) >= threshold for signs in itertools.product([-1, 1], repeat=4)) / 16
  assert abs(analysis.exact_sign_flip(values) - exact) < 1e-12
  comparisons += 1
 assert all(abs(a - b) < 1e-12 for a, b in zip(analysis.holm([.01, .02, .03, .2]), [.04, .06, .06, .2]))
 raw = ('A model output with repeated text.\n' * 1000).encode()
 with tempfile.TemporaryDirectory(prefix='aeo-transfer-check-') as tmp:
  runner.ROOT = Path(tmp)
  stream = io.StringIO()
  with contextlib.redirect_stdout(stream):
   runner.emit('results/test.txt', raw)
  text = stream.getvalue()
  assert collector.collect(text)['results/test.txt'] == raw
  manifest, *chunks = text.splitlines()
  prefix, obj = manifest.split(' ', 1)
  bad = json.loads(obj)
  bad['sha256'] = '0' * 64
  for label, damaged in [('hash', prefix + ' ' + json.dumps(bad) + '\n' + '\n'.join(chunks)), ('incomplete', manifest + '\n'), ('path', text.replace('results/test.txt', '../escape.txt'))]:
   try:
    collector.collect(damaged)
   except (AssertionError, ValueError):
    pass
   else:
    raise AssertionError('Corrupted transfer accepted: ' + label)
 out = {'all_pass': True, 'exhaustive_sign_flip_vectors': comparisons, 'holm_known_case': True, 'artifact_roundtrip': True, 'corrupt_hash_rejected': True, 'incomplete_transfer_rejected': True, 'path_escape_rejected': True, 'python_syntax': True, 'neural_forwards': 0}
 (ROOT / 'data/instrument_preflight.json').write_text(json.dumps(out, indent=2) + '\n')
 print(json.dumps(out))


if __name__ == '__main__':
 main()
