# Final evidence and reproducibility audit

This is a skeptical self-review and separate-algorithm verification by the same exposed assistant, not independent peer review.

| Issue | Evidence / disposition |
|---|---|
| Outcome-dependent primary design changes | No. The 16-file original freeze remains intact. Public registration 6b1e501 preceded original evaluation. |
| Post-result control selection | Yes, explicitly disclosed. The 11-file diagnostic freeze and public registration 0cfedd0 preceded its new forwards. The controls do not replace or rescue the original null. |
| Model and tokenizer identity | All 18 cached-file hashes verified before execution; exact revisions in data/model_manifest.json. Neither weights nor credentials are distributed. |
| Synthetic answer generation | Separate verifier imports neither primary generator nor analyzer; all labels, two-rule identifiability, splits and counterbalances pass. Altered label rejected. |
| Numerical consistency | Repeated batches exact on fixed controls; batch-1-vs-batch-4 maximum candidate-logit discrepancy 0.015625 in primary runs, below declared 0.1 tolerance, with unchanged control predictions. |
| Recorded scores and geometry | Saved logits, scores, primary effects, all primary RDMs and freeze hashes checked. Full numerical states included. |
| Statistical implementation | Additional exact integer sign-flip audit checks registered Monte Carlo p-values without changing tests or conclusions. |
| Task competence | Important limitation. Both models stayed near chance on unseen-rule tasks and favored A. No separate preregistered task-competence gate. Diagnostics narrow but do not uniquely explain the limitation. |
| Answer format | Constrained A/B is primary; native immediate-token accuracy separately reported. They differ in explicit-answer diagnostics. No post-hoc parsing or scoring rescue. |
| Low precision | Four Smol and 15 Qwen candidate ties; 108/768 and185/768 margins below 0.1. Declared A tie rule retained. No new precision run or rescoring. |
| Seed scope | A short two-step category example, not an extended sophisticated reasoning transcript. This is a limited context-package pilot. |
| Interpretation of geometry | Descriptive only. Baseline comparisons also change position/padding; RDM similarity is not causal equivalence or better reasoning. |
| Replication | Two small base models, not independent research groups or an evaluation of frontier chat assistants. Both primary comparisons failed their criteria. |
| Resource safety / cleanup | All four bounded model processes exited 0. No gate or cap stopped them; sampling does not establish OS isolation or exact GPU peaks. No spending/training/download/edit. |
| Publication | Explicit public authorization. Public exports exclude private configuration, original attachment, machine paths, credentials, runtime logs and unrelated repositories. Michael and ChatGPT/Codex credited; earlier model unknown. |
| Literature | Selected primary sources, reading depth and access failures in paper/EVIDENCE_LEDGER.md. No systematic coverage or novelty claim. |

The paper, protocol, raw records, figures and verification results travel together. A future study should establish competence on separate development items, then freeze new held-out questions before testing broader transfer or live collaboration.

## Larger-model follow-up audit

The table above describes the completed original study and diagnostic. The separately registered cloud follow-up has a different, incomplete scientific outcome:

| Issue | Evidence / disposition |
|---|---|
| Registration | All 21 files unchanged from public commit 0f99318, before larger-model forwards. |
| Hardware deviation | Initial L4 queue failure followed by one A10G-large allocation, publicly amended before neural results. Cumulative cap US$0.50; conservative lifecycle reserve US$0.16, exact invoice unavailable. |
| Mistral | 128 development records collected with SHA256 checks, decoded and verified. Native scores 36/64 style and 37/64 definition fail registered competence thresholds; no main predictions. |
| Instrument | Mistral repeated controls exact, batch-1 discrepancy 0.21875 with identical control decisions, within the declared 0.25 tolerance. This is not a global BF16 error bound. |
| Qwen runner bug | Model sampling defaults overrode supplied greedy settings; failed strict JSON instrument serialization. No usable development score. Failure preserved, not scored as zero. |
| Correction | Separate post-result random CPU model reproduced the default override and verified explicit greedy API flags. Candidate patch preserved; no corrected 8B/GPU run. Frozen buggy source retained. |
| Interpretation | Both main fields are null; no main effect estimate or scientific null. Replication booleans mean criterion not established. No model/prompt/threshold/score rescue. |
| Cleanup | Both platform jobs terminal; active-job list empty. No third submission, credit purchase, subscription change, training, weight edit or schedule. |

The [full follow-up report](followups/hf-larger-models/RESULTS.md) links raw development records, deployment diagnosis, algorithmic verification and the correction check. These are checks by the same exposed author, not independent peer review. The original paper and numerical results were not rewritten.
