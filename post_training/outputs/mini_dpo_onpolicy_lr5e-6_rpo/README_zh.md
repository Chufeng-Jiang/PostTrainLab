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

[English](./README.md) | **简体中文**

# 模型卡 · `mini_dpo_onpolicy_lr5e-6_rpo`

这是 [PostTrainLab](../../../README_zh.md) 电商客服后训练实验中基于 Qwen3-0.6B 训练的 LoRA 适配器。训练使用 [TRL](https://github.com/huggingface/trl) 和直接偏好优化（DPO）。

## 快速评测

请先按[后训练指南](../../README_zh.md)准备环境和测试集。在 `post_training/` 下运行以下命令。基座模型应位于 `models/Qwen3-0.6B/`，本次实验的适配器权重应位于 `outputs/mini_dpo_onpolicy_lr5e-6_rpo/`。仓库未包含这些权重。

```bash
python scripts/07_evaluate.py --backend hf --model models/Qwen3-0.6B \
  --adapter outputs/mini_dpo_onpolicy_lr5e-6_rpo --exp_name mini_dpo_onpolicy_lr5e-6_rpo_eval
```

## 框架版本

- PEFT 0.17.1
- TRL: 0.24.0
- Transformers: 4.57.6
- Pytorch: 2.8.0
- Datasets: 4.5.0
- Tokenizers: 0.22.2

## 引用

引用 DPO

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

引用 TRL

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
