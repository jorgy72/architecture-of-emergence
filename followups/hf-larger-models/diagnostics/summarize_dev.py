"""Descriptive audit of saved development records; no main inference or rescoring."""
import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    probes = {p['id']: p for p in json.loads((ROOT / 'data/dev_probes.json').read_text())}
    rows = [json.loads(line) for line in (ROOT / 'results/mistral7_dev_predictions.jsonl').read_text().splitlines()]
    assert len(rows) == 128
    result = {
        'scope': 'Post-result descriptive development audit only. No context-effect test or corrected score.',
        'model': 'mistral7', 'conditions': {}, 'main_evaluations': 0,
        'thresholds_correct_of_64': {'style_minimum': 55, 'definition_minimum': 58, 'style_headroom_maximum': 60},
        'style_each_family_minimum_correct_of_16': 12,
    }
    for condition in ['style', 'definition']:
        group = [r for r in rows if r['condition'] == condition]
        assert len(group) == 64
        truth = lambda r: probes[r['id']]['answer']
        entry = {
            'n': len(group),
            'native_correct': sum(r['native_choice'] == truth(r) for r in group),
            'constrained_correct': sum(r['constrained_choice'] == truth(r) for r in group),
            'native_choices': dict(Counter(r['native_choice'] or 'INVALID' for r in group)),
            'constrained_choices': dict(Counter(r['constrained_choice'] for r in group)),
            'by_target_native_correct': {a: sum(r['native_choice'] == a for r in group if truth(r) == a) for a in ['A', 'B']},
            'by_family_native_correct': {f: sum(r['native_choice'] == truth(r) for r in group if r['family'] == f) for f in ['comparison', 'parity', 'boundary', 'length']},
            'median_first_step_candidate_mass': statistics.median(r['candidate_mass'] for r in group),
            'candidate_margins_below_0_25': sum(abs(r['logit_A'] - r['logit_B']) < .25 for r in group),
            'invalid_outputs': [{'id': r['id'], 'generated_text': r['generated_text']} for r in group if r['native_choice'] is None],
        }
        result['conditions'][condition] = entry
    (ROOT / 'results/development_descriptives.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
