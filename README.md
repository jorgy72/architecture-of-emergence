# Architecture of Emergence

**A critical revision and a preregistered pilot on definitions, context, and representation in small language models.**

By Michael Jorgensen (@jorgy72), with ChatGPT / Codex (OpenAI). This project develops ideas from an older model-generated essay supplied by Michael. The earlier model's identity is unknown. Cited researchers and model developers retain credit for their work.

## Status

**Primary pilot completed: no registered benefit in either model.** Across1,536 scored evaluations, correct definitions and an unrelated reasoning seed did not improve the specified task accuracy over the style control. Both models were near chance and strongly biased toward A; internal representation changes did not establish better reasoning. A separately registered copying/retrieval diagnostic follows to investigate the task-usage limitation. It does not alter the primary null result.

The original protocol/code/data were publicly committed before neural evaluation: [registration6b1e501](https://github.com/jorgy72/architecture-of-emergence/commit/6b1e501286f41e77741c294701e1ad8dc8bf04d7). This is a small preregistered synthetic pilot, not an established theory of emergence or a demonstration of general intelligence improvement.

## Questions

1. Do explicit definitions help when examples already identify the task's rule?
2. Do reasoning examples on separate subject matter improve new-task accuracy relative to fluent advice?
3. Can internal representations change without a corresponding performance benefit?

Four synthetic task families,64 worlds,128 paired probes, six contexts, and two locally cached base-model candidates. The full protocol specifies resource gates, controls, scoring, multiplicity correction, stopping rules, and interpretation limits.

- [Preregistration](PREREGISTRATION.md)
- [Frozen data and model revisions](data/)
- [Source code](src/)
- [Lab notebook](LAB_NOTEBOOK.md)
- [Results](RESULTS.md) once available
- [Revised working paper](paper/paper.md) once available

## Reproduction

Model inference is optional for inspecting the results. This repository does not contain model weights, credentials, or personal conversations. The numerical activation files contain only the published synthetic prompts.

Use Python3.9 with the pinned packages in `requirements.txt`. MPS inference requires an Apple machine with sufficient memory; the original machine has8GiB. Model weights must already be cached at the exact revisions in `data/model_manifest.json`. The runner is deliberately offline and does not download them.

Create an ignored `.local.json`:

```json
{
  "models": {
    "smol": {"model": "HuggingFaceTB/SmolLM2-360M", "revision": "f8027fd0eaeea54caa13c31d31b9fdc459c38b49", "snapshot": "/your/cache/smol-snapshot"},
    "qwen": {"model": "Qwen/Qwen2.5-0.5B", "revision": "060db6499f32faf8b98477b0a26969ef7d8b9987", "snapshot": "/your/cache/qwen-snapshot"}
  }
}
```

The completed original run must not be overwritten. For a new run, use a separate copy/output directory and a new protocol if you change the design. Original preparation and execution order:

```sh
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTHONDONTWRITEBYTECODE=1
python src/prepare.py
python src/verify.py --preflight
# Freeze files and commit before evaluation; see FREEZE.json.
python src/launch.py
python src/analyze.py
python src/verify.py
```

After results are published, `python src/analyze.py` and `python src/verify.py` reproduce analysis/verification from the saved predictions and states without loading either model. Analysis requires NumPy/SciPy; optional plots require Matplotlib3.9.4. Paper rendering uses ReportLab and does not affect experimental results.

## Interpretation

Constrained A/B selection and native immediate-token accuracy are reported separately. The tasks use familiar comparisons, parity, character positions, and string length; success is not evidence that a model acquired a new general capability. A geometry change is not a reasoning benefit. The static-prefix experiment does not test live human-AI collaboration. Verification uses a separate algorithm by the same exposed author, not independent peer review.

No spending, training, weight editing, new model download, or external inference service is used. Original essay preserved locally by the hash in `data/original_provenance.json`.
