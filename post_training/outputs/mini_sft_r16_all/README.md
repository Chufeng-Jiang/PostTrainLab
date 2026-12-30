---
library_name: peft
model_name: mini_sft_r16_all
tags:
- base_model:adapter:./models/Qwen3-0.6B
- lora
- sft
- transformers
- trl
licence: license
base_model: ./models/Qwen3-0.6B
pipeline_tag: text-generation
---

**English** | [简体中文](./README_zh.md)

# Model card · `mini_sft_r16_all`

This LoRA adapter was trained on Qwen3-0.6B for the [PostTrainLab](../../../README.md) customer support post-training experiments using [TRL](https://github.com/huggingface/trl). This model was trained with SFT.

## Quick evaluation

Follow the [post-training guide](../../README.md) to prepare the environment and test set. Run the command below from `post_training/` with the base model in `models/Qwen3-0.6B/` and the trained adapter weights in `outputs/mini_sft_r16_all/`. The repository does not include these weights.

```bash
python scripts/07_evaluate.py --backend hf --model models/Qwen3-0.6B \
  --adapter outputs/mini_sft_r16_all --exp_name mini_sft_r16_all_eval
```

## Framework versions

- PEFT 0.17.1
- TRL: 0.24.0
- Transformers: 4.57.6
- Pytorch: 2.8.0
- Datasets: 4.5.0
- Tokenizers: 0.22.2

## Citations

Cite TRL

```bibtex
@misc{vonwerra2022trl,
	title        = {{TRL: Transformer Reinforcement Learning}},
	author       = {Leandro von Werra and Younes Belkada and Lewis Tunstall and Edward Beeching and Tristan Thrush and Nathan Lambert and Shengyi Huang and Kashif Rasul and Quentin Gallou{\'e}dec},
	year         = 2020,
	journal      = {GitHub repository},
	publisher    = {GitHub},
	howpublished = {\url{https://github.com/huggingface/trl}}
}
```
