# Prelaunch self-review

Same exposed assistant, not independent review. No model forwards or GPU job yet.

| Issue | Disposition |
|---|---|
| Original null | Preserved. This is a separate, explicitly post-result follow-up. |
| Size claim | Cannot isolate size: instruction tuning, chat wrapping, scoring and precision also change. |
| Competence versus improvement | Separate development competence and ceiling gates. A stopped gate is no main result. |
| Test reuse | Main benchmark is reused and public. No fresh-domain/general-reasoning claim. |
| Gate selection | Models are selected for development usability and headroom; this limits generalization even with held-out main queries. |
| Answer format | Four-token greedy native output is primary; exact A/B after whitespace stripping only. Constrained scoring is secondary. |
| Padding | Noncanonical token-level prefix assembly is declared and equal-length checked. No effect attributed solely to reasoning content. |
| Dependencies | Pinned deployment packages; tokenizer conversion/Jinja and offline metadata failures resolved before forwards. Files load from pinned local snapshots with explicit regex behavior and hashes. |
| Verification | Separate label/split/counterbalance verifier; corrupted labels rejected. All encoded inputs and candidate boundaries reconstructed. Statistical implementation checked against exhaustive small distributions; output transfer rejects corrupt hashes, missing chunks and path escape. |
| Cloud uncertainty | CUDA execution itself remains untested until the approved job. Dependency/download/driver/precision failures may prevent scientific results; no automatic paid retry. |
| Resources and price | One L4, sequential models, bfloat16, 30-minute platform timeout, 25-minute internal stop, no schedule or top-up. US$0.50 proposed authorization; actual billed lifecycle must be checked. |
| Outputs | No activation capture. Compressed predictions/runtime artifacts return through checked log chunks without upload secrets. Partial output must remain labeled partial. |
| Privacy and credit | Synthetic prompts only. No conversations, original attachment, local machine paths or credentials in cloud/public inputs. Michael with ChatGPT/Codex credited. |

The preflight establishes data and bookkeeping, not task competence, a successful GPU deployment, or a context benefit. No numerical outcome is available yet.
