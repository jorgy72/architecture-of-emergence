"""Post-result API regression check; tiny random CPU model, no Hub downloads.

This checks a deployment correction, not task competence or the paper's hypothesis.
Run with Transformers 4.57.3 and PyTorch 2.8.0. No frozen runner is modified.
"""
import hashlib
import inspect
import json
import math
from pathlib import Path

import torch
import transformers
from transformers import GenerationConfig, Qwen3Config, Qwen3ForCausalLM

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert transformers.__version__ == '4.57.3'
    assert torch.__version__.split('+')[0] == '2.8.0'
    torch.set_num_threads(2)
    torch.manual_seed(2026120805)
    model = Qwen3ForCausalLM(Qwen3Config(
        vocab_size=128, hidden_size=32, intermediate_size=64,
        num_hidden_layers=1, num_attention_heads=4, num_key_value_heads=2,
        head_dim=8, max_position_embeddings=64,
        bos_token_id=1, eos_token_id=127, pad_token_id=0,
    )).eval()
    # Values copied from the pinned Qwen3-8B generation_config.json, with only
    # special-token IDs remapped to this tiny model's vocabulary.
    model.generation_config = GenerationConfig(
        bos_token_id=1, do_sample=True, eos_token_id=[127, 126],
        pad_token_id=0, temperature=.6, top_k=20, top_p=.95,
        transformers_version='4.51.0',
    )
    registered = GenerationConfig(
        do_sample=False, max_new_tokens=4, repetition_penalty=1.,
        no_repeat_ngram_size=0, eos_token_id=[127, 126],
        pad_token_id=0, use_cache=True,
    )
    old_effective, _ = model._prepare_generation_config(registered)
    assert old_effective.do_sample is True
    correction = {'use_model_defaults': False, 'do_sample': False}
    fixed_effective, _ = model._prepare_generation_config(registered, **correction)
    assert fixed_effective.do_sample is False
    assert fixed_effective.get_generation_mode().value == 'greedy_search'
    assert fixed_effective.num_beams == 1
    assert fixed_effective.repetition_penalty == 1.
    assert fixed_effective.no_repeat_ngram_size == 0
    assert fixed_effective.max_new_tokens == 4
    ids = torch.tensor([[1, 5, 9, 13], [1, 17, 21, 25]])
    mask = torch.ones_like(ids)
    common = dict(input_ids=ids, attention_mask=mask,
                  generation_config=registered, output_scores=True,
                  return_dict_in_generate=True)
    with torch.inference_mode():
        old = model.generate(**common)
        fixed = model.generate(**common, **correction)
        repeat = model.generate(**common, **correction)
    # Sampling processors exclude tokens with -inf. Repeated -inf candidate
    # scores explain why a max-error calculation can become non-JSON-finite.
    old_has_excluded = bool(torch.isneginf(old.scores[0]).any())
    assert old_has_excluded
    nonfinite = abs(float('-inf') - float('-inf'))
    assert math.isnan(nonfinite)
    try:
        json.dumps({'candidate_error': nonfinite}, allow_nan=False)
    except ValueError:
        nonfinite_rejected = True
    else:
        raise AssertionError('Non-finite JSON negative control escaped')
    assert all(bool(torch.isfinite(s).all()) for s in fixed.scores)
    assert torch.equal(fixed.sequences, repeat.sequences)
    assert torch.equal(fixed.scores[0], repeat.scores[0])
    assert torch.equal(fixed.sequences[:, ids.shape[1]], fixed.scores[0].argmax(-1))
    # Configuration objects must not be changed as an accidental side effect.
    assert registered.do_sample is False and model.generation_config.do_sample is True
    source = inspect.getsource(transformers.generation.utils.GenerationMixin._prepare_generation_config)
    receipt = {
        'scope': 'Post-result software check on a randomly initialized CPU model; no benchmark prompts, pretrained weights, GPU, or paid inference.',
        'torch': torch.__version__, 'transformers': transformers.__version__,
        'random_seed': 2026120805, 'device': 'cpu',
        'parameters': sum(p.numel() for p in model.parameters()),
        'model_weights_downloaded': False,
        'original_default_override_reproduced': old_effective.do_sample,
        'original_generation_mode': old_effective.get_generation_mode().value,
        'original_sampling_scores_include_negative_infinity': old_has_excluded,
        'nonfinite_json_failure_reproduced': nonfinite_rejected,
        'corrected_generate_kwargs': correction,
        'corrected_generation_mode': fixed_effective.get_generation_mode().value,
        'corrected_scores_finite': True,
        'corrected_first_token_matches_argmax': True,
        'corrected_repeated_outputs_and_first_scores_identical': True,
        'registered_and_model_configs_unchanged': True,
        'generation_prepare_source_sha256': hashlib.sha256(source.encode()).hexdigest(),
        'check_source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'all_pass': True,
        'limitation': 'Does not validate Qwen3-8B on CUDA/BF16, batch invariance, task competence, or a context benefit; no corrected cloud run was made.',
    }
    path = ROOT / 'results/generation_contract_check.json'
    path.write_text(json.dumps(receipt, indent=2, allow_nan=False) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
