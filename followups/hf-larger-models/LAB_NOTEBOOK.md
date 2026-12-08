# Larger-model follow-up notebook

Michael Jorgensen (@jorgy72), with ChatGPT / Codex (OpenAI). 8 December 2026 UTC.

1. **Current question:** Will definitions or an unrelated reasoning example improve behavior when larger instruction-capable models can use this task format?
2. **Current model:** Context may change usable task specification; size alone cannot be isolated with this design.
3. **Competing hypotheses:** Correct-rule benefit, generic context/style effects, format/label effects, insufficient competence, and ceiling effects.
4. **Assumptions:** Native short answers can measure this binary decision; the development gate predicts main usability imperfectly; no geometry is inferred.
5. **Experiments run:** Data/tokenization/verification complete. One approved L4 submission failed in the hardware queue, without any neural evaluation. A public prospective hardware amendment is prepared.
6. **Results:** Scientific outcomes unavailable until an approved run. Gate failures must be reported as feasibility limitations.
7. **Failed approaches:** Initial tokenizer preparation in the older study's environment completed Qwen but failed Mistral with missing conversion dependencies. No forwards occurred. A separate temporary environment with the prospective Transformers/tokenizer versions and SentencePiece/Protobuf was prepared; original environments and source retained. The minimal new environment initially lacked Jinja2; that preparation attempt stopped before encoding completed, and Jinja2 was then explicitly pinned. All later tokenizer preparation completed without any model forwards.
8. **Surprises/anomalies:** None scientific. Connected account access is not a credit-balance or job-success check.
9. **Strongest evidence for:** No new behavioral evidence; the previous diagnostic supports basic output/retrieval feasibility in much smaller models only.
10. **Strongest evidence against:** Prior primary null is real for its model/task/format combination. Greater task competence could produce a ceiling instead of a useful comparison.
11. **Kill zones:** Stop on competence, headroom, instrumentation, resource or budget failure; do not choose a new model or scoring rule afterward.
12. **Robust findings:** No larger-model result yet. Frozen preparation and separate verification establish inputs, not neural ability.
13. **Speculation:** Better task usability may make the context-effect question more discriminating; it may instead reveal a ceiling.
14. **Useful abstraction:** Separate entitlement, available credit, executed computation, task competence, room for improvement, and evidence of benefit.
15. **Next experiment:** One final infrastructure allocation on A10G-large under the same approved US$0.50 cumulative cap, as explicitly amended. No change to scientific inputs or thresholds.
16. **Confidence/uncertainty:** Main questions are reused; models, instruction tuning, chat format, precision and scoring all change. Gates are noisy small screens and cannot establish broad competence. No independent reviewer or causal size comparison.

## Preparation and provenance

Pinned model cards/revisions checked against Hugging Face APIs; both are public and ungated. Official Jobs pricing, configuration, tool help and parameter forms inspected. The source list is bounded to deployment/model records, not a new literature review. Cloud computation is separated from local data checks; user conversations, original essay, private configuration and authentication secrets are excluded from the submission. No job, inference payment, credit purchase, account change or model-weight download has occurred in this preparation.

Sources: https://huggingface.co/docs/hub/jobs-pricing ; https://huggingface.co/docs/hub/jobs-configuration ; https://huggingface.co/docs/huggingface_hub/guides/jobs ; pinned model cards linked in data/models.json.

## Preflight closure

Both 896-row encoded sets prepared with Transformers 4.57.3; maximum inputs 250/255 tokens. Separate label/split/counterbalance checks passed; final candidate-boundary and snapshot reconstruction checks also passed after the loader correction described below. Exhaustive sign-flip agreement on 625 four-world vectors, Holm known case, chunk roundtrip, and corrupted/incomplete/path-escape transfer controls pass. These are technical checks only; no neural outcomes exist.

An offline decoded-input verification attempt exposed an unconditional remote metadata lookup in Transformers 4.57.3. It stopped without model forwards. Tokenizer loading was changed prospectively to pinned local snapshots, explicit regex behavior, and SHA256 file checks; no scientific threshold or outcome changed.

## Approved cloud execution

The user approved the proposed US$0.50 cap with “Proceed”. One job submitted at 2026-12-08T02:35:24.833Z: https://huggingface.co/jobs/Jorgy72/6b176cecee3e16bc21b3e472 . Confirmed l4x1, 1800-second timeout, 300-second scheduling timeout, no secrets. Public freeze and all 21 files verified before submission. Currently queued; no scientific outcome yet.

Original local filesystem reads stalled. Continued from an anonymous public clone at the exact registration commit; protocol/source/data unchanged. No scientific retry or scoring amendment. Operational approval and submission receipt retained privately.

## Queue failure and prospective amendment

At 2026-12-08T02:40:55Z the L4 job was confirmed ERROR: no requested machine within 5 minutes. No logs, loading or forwards. Matching active-job list empty. Record infrastructure_attempt1.json preserves the failure. Explicitly amended the one-submission operational plan before any scientific result: one A10G-large allocation, 12-minute platform timeout, operator cancellation at 14 minutes after submission, cumulative cap unchanged. Scientific FREEZE and all 21 files remain intact. This does not permit rescue after a competence/instrument/main outcome.
