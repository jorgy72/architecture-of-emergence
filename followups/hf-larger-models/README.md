# Hugging Face larger-model follow-up

**Attempt closed: Mistral failed the development competence gate; Qwen stopped on a runner bug before its screen. No main comparisons ran.** These outcomes do not test or reject a context benefit.

- Models: Qwen3-8B and Mistral-7B-Instruct-v0.3, pinned in data/models.json.
- New competence and ceiling screens precede main evaluation. A gate failure can end this attempt without a main result.
- Main questions reuse the original published benchmark; this is not new task-family generalization or a clean parameter-count comparison.
- Native chat generation is primary; constrained A/B scoring is secondary. No activation experiment is planned here.
- [Results and limitations](RESULTS.md), [protocol](PREREGISTRATION.md), source and verification receipts are included. Existing small-model results and paper remain unchanged.

The user approved a US$0.50 total compute cap. The first L4 allocation timed out without obtaining hardware. One A10G submission followed the public infrastructure amendment. Both jobs ended; no third submission, top-up, training, weight edit, or schedule was made. The [execution receipt](results/execution_receipt.json) records a conservative US$0.16 combined lifecycle cost allowance, not an exact invoice.

From this folder, `python src/verify.py --decode`, `python src/analyze.py`, and `python diagnostics/summarize_dev.py` reproduce verification, frozen analysis and descriptive development counts without loading pretrained weights. Decoding checks may download pinned tokenizer files. All 21 frozen source/data/protocol files are unchanged. The protocol retains its preparation-time wording and original hardware plan as a historical record.

Mistral completed 128 development predictions: style 36/64 correct and definition 37/64, below the required 55/64 and 58/64. Its instrument checks passed. Qwen's requested greedy generation was overridden by model-specific sampling defaults; it failed during instrument serialization. Its missing results are not an accuracy of zero.

`results/summary.json` has `main: null` for both models. Its `replicated_benefit: false` fields mean the replication criterion was not established, not that a completed main test found a null effect. Same exposed assistant verification is not independent peer review.

Michael Jorgensen (@jorgy72), with ChatGPT / Codex (OpenAI).

See the [infrastructure amendment](INFRASTRUCTURE_AMENDMENT.md) for the change to A10G-large, with a 12-minute platform timeout and 14-minute operator deadline.

The [deployment diagnosis](results/deployment_diagnosis.json), [local regression receipt](results/generation_contract_check.json), and [candidate patch](diagnostics/greedy_generation.patch) preserve the failure and a tested API correction. The check uses a tiny randomly initialized CPU model, no benchmark prompts, pretrained-weight downloads or paid compute. Explicit `use_model_defaults=False, do_sample=False` restores greedy generation in Transformers 4.57.3. This does not validate Qwen3-8B on CUDA or establish task competence.

The frozen runner is preserved, including its bug. Do not submit it again as a corrected study. Any future corrected cloud run needs a separate prospective registration and confirmed compute scope. No prompts, gates or scores have been changed to rescue this attempt.
