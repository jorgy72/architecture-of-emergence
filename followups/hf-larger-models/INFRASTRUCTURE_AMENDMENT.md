# Prospective infrastructure amendment — 8 December 2026

The first job (6b176cecee3e16bc21b3e472) never obtained an L4 and ended ERROR after its five-minute scheduling timeout. No logs, model loading or neural forwards occurred. This is an infrastructure failure, not a scientific null.

The original one-submission/no-retry operational plan is explicitly amended to permit one second infrastructure submission under the user's existing **US$0.50 cumulative cap**. This is an assistant operational decision to complete the authorized experiment, not new spending authorization. It does not permit any retry after neural or instrument outcomes. No model, gate, prefix, dataset, scoring rule, statistical test, package, or frozen source changes.

Use **a10g-large** instead of l4x1: 24 GB GPU memory, 46 GB CPU RAM; bfloat16 on Ampere. Official rate rechecked: **US$1.50/hour**. Set platform timeout **12 minutes**, scheduling timeout **5 minutes**, and cancel at **14 minutes after submission** if not terminal. The original 25-minute internal stop remains an outer guard; the shorter platform/operator limits take precedence. There will be no third submission, top-up, training, weight edit, or schedule.

Twelve running minutes is US$0.30 before startup/rounding. Reserve US$0.08 conservatively for the whole first job lifecycle even though only an unbilled queue was observed. Fourteen minutes of the second job plus that reserve is US$0.43; remaining room covers cancellation latency. Monitor at intervals no longer than one minute and preserve actual observed terminal time. The exact invoice is not exposed; report conservative lifecycle bounds rather than inventing an exact charge.

All original 21 frozen follow-up files remain byte-for-byte unchanged. This amendment is publicly committed and verified before the second submission and before any larger-model inference. Hardware and duration deviations must travel with the results. Missing or incomplete outputs stay missing, with no hypothesis conclusion from them.

Pricing source: https://huggingface.co/docs/hub/jobs-pricing . The change affects deployment resources only; the scientific test and interpretation limits remain the registered ones.
