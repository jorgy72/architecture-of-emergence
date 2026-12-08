# Larger-model attempt: screening and software failure

Michael Jorgensen (@jorgy72), with ChatGPT / Codex (OpenAI). 8 December 2026 UTC.

**No main context-effect experiment ran.** Mistral missed the registered competence threshold. Qwen stopped on a software/configuration failure before its development screen completed. The larger-model hypothesis is therefore untested, rather than supported or refuted.

## Mistral-7B-Instruct-v0.3

All 128 planned development records were returned and hash-checked. Native generation, at most four tokens, exact A/B after whitespace removal is the registered primary score; two longer definition answers remain invalid and wrong.

| Development condition | Native correct | Required for competence | Invalid | First-step constrained A/B correct |
|---|---:|---:|---:|---:|
| Style control | 36/64 (56.25%) | At least 55/64 | 0 | 32/64 |
| Correct definition | 37/64 (57.81%) | At least 58/64 | 2 | 35/64 |

Style scores were 9/16 comparison, 10/16 parity, 9/16 boundary and 8/16 length; every family missed the 12/16 requirement. The headroom condition passed, but competence did not, so the registered runner correctly skipped main evaluation. The one-answer development difference is descriptive and is not a registered main treatment estimate.

Fixed instrument controls passed: repeated-batch candidate logits matched exactly; batch-1 versus batch-4 maximum discrepancy was 0.21875, below the registered 0.25 tolerance, with identical control output text and constrained decisions. This limited check does not bound every BF16 prediction. Six of 128 first-step A/B margins were below 0.25. Median first-step A/B probability mass was approximately 0.00000687 for style and 0.0000124 for definitions; constrained choices at that token position should not be mistaken for native completed answers. Full generation IDs/text and unadjusted scores are preserved.

The separate verifier rechecked saved IDs/text with pinned tokenizers, labels, balanced splits, development/main query disjointness, copied-main hashes, candidate IDs, gate decisions and all frozen files. These checks passed. Verification is by a separate algorithm from the same exposed assistant, not independent peer review.

## Qwen3-8B

Qwen loaded and executed instrument controls, then failed while serializing its instrument receipt with `ValueError: Out of range float values are not JSON compliant`. No development prediction file or gate score was saved. It has no usable competence or main result.

The job log reported that model defaults had changed `do_sample` to true, with temperature 0.6, top-k 20 and top-p 0.95. Inspection of [Transformers 4.57.3 configuration merging](https://github.com/huggingface/transformers/blob/v4.57.3/src/transformers/generation/utils.py#L1756-L1808) and the [pinned Qwen generation configuration](https://huggingface.co/Qwen/Qwen3-8B/blob/b968826d9c46dd6066d109eabc6255188de91218/generation_config.json) confirms a runner bug: a false value in a supplied GenerationConfig can be treated as a global default and replaced with the model's true value. The registered greedy mode was not enforced. Mistral's older model-default version does not trigger this merge branch; no equivalent sampling override was logged for Mistral.

Sampling filters can produce negative-infinite candidate scores, which can yield non-finite differences or normalized probabilities and fail strict JSON encoding. A local 17,520-parameter random CPU Qwen3 model reproduced the sampling override, excluded-token infinities, and non-finite JSON rejection. The original Qwen candidate scores were not saved, so that exact non-finite value cannot be reconstructed. This is a supported failure explanation, not a claim that the 8B model itself cannot reason or run numerically.

The same local check verified explicit `use_model_defaults=False, do_sample=False`: greedy mode, finite scores, first token equal to the score argmax, and identical repeated outputs. A minimal candidate patch adds these settings, an effective-mode assertion and a finite-score guard. It is preserved separately; the frozen source was not edited. No corrected pretrained/GPU run was made and no outcomes were rescored.

## Execution and spending

The original public registration preceded all larger-model forwards. The first L4 submission ended after its hardware queue timeout without obtaining a machine. A publicly committed prospective infrastructure amendment allowed one A10G-large submission with a 12-minute platform timeout under the same US$0.50 cumulative cap. Hardware/duration deviations are explicit; all 21 scientific files retain their original hashes.

The A10G job was created at 02:45:03.875 UTC and the server reports it finished at 02:46:36.410 UTC. Its platform status is COMPLETED because the runner catches per-model exceptions; this does not mean the scientific study completed. Both jobs are terminal and the final active-job check returned none. There was no third submission or post-outcome retry.

At the [verified published rates](https://huggingface.co/docs/hub/jobs-pricing), a conservative US$0.16 combined allowance covers both full creation-to-observed-terminal lifecycles, including queue time and rounding room. Queue time is ordinarily unbilled. Exact charges and remaining account credits are not exposed by the tool, so this is not an invoice or confirmed balance. No credit purchase, new subscription or schedule was made.

## Interpretation and preserved evidence

The registered competence prerequisites failed or were unavailable. Neither model produced main predictions, effect estimates, confidence intervals or main p-values. The analysis retains `main: null`; boolean replication fields of false merely indicate that the criterion was not established. No main scientific null is inferred.

Mistral's weak performance applies to this exact short-answer, padded synthetic format; it is not a broad capability judgment. Size, tuning, chat formatting, precision and scoring changed together. A static-prefix test is not a test of live relational collaboration. The main benchmark is reused and the development gate has only 64 probes per condition. No independent review occurred.

Evidence: [raw development predictions](results/mistral7_dev_predictions.jsonl), [gate](results/mistral7_gate.json), [instrument](results/mistral7_instrument.json), [descriptive audit](results/development_descriptives.json), [verification](results/verification.json), [frozen analysis](results/summary.json), [runtime lifecycle](results/lifecycle.json), [execution receipt](results/execution_receipt.json), [deployment diagnosis](results/deployment_diagnosis.json), and [local regression](results/generation_contract_check.json). Original primary/diagnostic results and the revised paper are preserved unchanged.
