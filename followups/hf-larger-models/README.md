# Hugging Face larger-model follow-up

Prepared under Michael's request to rerun with bigger Hugging Face models. **Compute approved up to US$0.50 total. The first L4 allocation timed out without any model running; a prospective infrastructure amendment permits one A10G submission within that same cap.**

- Models: Qwen3-8B and Mistral-7B-Instruct-v0.3, pinned in data/models.json.
- New competence and ceiling screens precede main evaluation. A gate failure can end this attempt without a main result.
- Main questions reuse the original published benchmark; this is not new task-family generalization or a clean parameter-count comparison.
- Native chat generation is primary; constrained A/B scoring is secondary. No activation experiment is planned here.
- [Protocol](PREREGISTRATION.md), source and preflight receipts are included. Existing results and paper remain unchanged.

The cloud job has a 30-minute timeout on one US$0.80/hour L4, with no retry, top-up or schedule. The US$0.50 proposed budget allows startup overhead; available credit must be established at execution. Authentication does not by itself establish available credit or a successful job.

No neural forwards occur during preparation. `python src/prepare.py` creates/checks data; `python src/prepare.py --tokenize` downloads only pinned tokenizers and encodes prompts; `python src/verify.py` checks labels and encoded inputs. Full cloud inference uses `src/cloud_run.py` only after spend approval and public freeze verification. `src/collect.py LOGFILE` reconstructs checked output artifacts from logs, and `src/analyze.py` analyzes saved predictions without loading a model.

Michael Jorgensen (@jorgy72), with ChatGPT / Codex (OpenAI).

See [infrastructure amendment](INFRASTRUCTURE_AMENDMENT.md) for the explicit change from one L4 submission to a second allocation on A10G-large, with a 12-minute platform timeout and 14-minute operator deadline. Original scientific inputs/source remain frozen; no neural outcomes yet.
