---
library_name: peft
model_name: mini_dpo_onpolicy_lr5e-6_rpo
tags:
- base_model:adapter:./models/Qwen3-0.6B
- dpo
- lora
- transformers
- trl
licence: license
base_model: ./models/Qwen3-0.6B
pipeline_tag: text-generation
---

**English** | [简体中文](./README_zh.md)

# Model card · `mini_dpo_onpolicy_lr5e-6_rpo`

This LoRA adapter was trained on Qwen3-0.6B for the [PostTrainLab](../../../README.md) customer support post-training experiments using [TRL](https://github.com/huggingface/trl). This model was trained with DPO, a method introduced in [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://huggingface.co/papers/2305.18290).

## Quick evaluation

Follow the [post-training guide](../../README.md) to prepare the environment and test set. Run the command below from `post_training/` with the base model in `models/Qwen3-0.6B/` and the trained adapter weights in `outputs/mini_dpo_onpolicy_lr5e-6_rpo/`. The repository does not include these weights.

```bash
python scripts/07_evaluate.py --backend hf --model models/Qwen3-0.6B \
  --adapter outputs/mini_dpo_onpolicy_lr5e-6_rpo --exp_name mini_dpo_onpolicy_lr5e-6_rpo_eval
```

## Framework versions

- PEFT 0.17.1
- TRL: 0.24.0
- Transformers: 4.57.6
- Pytorch: 2.8.0
- Datasets: 4.5.0
- Tokenizers: 0.22.2

## Citations

Cite DPO

```bibtex
@inproceedings{rafailov2023direct,
    title        = {{Direct Preference Optimization: Your Language Model is Secretly a Reward Model}},
    author       = {Rafael Rafailov and Archit Sharma and Eric Mitchell and Christopher D. Manning and Stefano Ermon and Chelsea Finn},
    year         = 2023,
    booktitle    = {Advances in Neural Information Processing Systems 36: Annual Conference on Neural Information Processing Systems 2023, NeurIPS 2023, New Orleans, LA, USA, December 10 - 16, 2023},
    url          = {http://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html},
    editor       = {Alice Oh and Tristan Naumann and Amir Globerson and Kate Saenko and Moritz Hardt and Sergey Levine},
}
```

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
