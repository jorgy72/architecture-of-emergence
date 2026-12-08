# Pilot results

Constrained binary choice on synthetic tasks; not a test of general intelligence or human-AI joint refinement.

| Model | Context | Constrained correct | Native token correct | Mean A/B mass |
|---|---|---:|---:|---:|
| smol | baseline | 64/128 | 64/128 | 0.773 |
| smol | neutral | 65/128 | 65/128 | 0.830 |
| smol | style | 65/128 | 65/128 | 0.824 |
| smol | definition | 65/128 | 65/128 | 0.849 |
| smol | misleading | 65/128 | 65/128 | 0.849 |
| smol | reasoning | 62/128 | 62/128 | 0.838 |
| qwen | baseline | 63/128 | 63/128 | 0.937 |
| qwen | neutral | 62/128 | 62/128 | 0.898 |
| qwen | style | 66/128 | 66/128 | 0.906 |
| qwen | definition | 64/128 | 64/128 | 0.956 |
| qwen | misleading | 64/128 | 64/128 | 0.956 |
| qwen | reasoning | 65/128 | 65/128 | 0.931 |

## Preregistered paired comparisons

| Model | Comparison | Gain in percentage points | 95% world bootstrap interval | Holm p | Registered benefit |
|---|---|---:|---|---:|---|
| smol | definition-style | 0.00 | [-3.91, 3.91] | 1.0000 | False |
| smol | reasoning-style | -2.34 | [-5.47, 0.78] | 1.0000 | False |
| qwen | definition-style | -1.56 | [-6.25, 2.34] | 1.0000 | False |
| qwen | reasoning-style | -0.78 | [-4.69, 3.12] | 1.0000 | False |

No registered replicated benefit: True. Missing runs are not null effects. Geometry is descriptive; causal mediation and broad transfer were not tested.
