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

[English](./README.md) | **简体中文**

# 模型卡 · `mini_sft_r16_all`

这是 [PostTrainLab](../../../README_zh.md) 电商客服后训练实验中基于 Qwen3-0.6B 训练的 LoRA 适配器。训练使用 [TRL](https://github.com/huggingface/trl) 和监督微调（SFT）。

## 快速评测

请先按[后训练指南](../../README_zh.md)准备环境和测试集。在 `post_training/` 下运行以下命令。基座模型应位于 `models/Qwen3-0.6B/`，本次实验的适配器权重应位于 `outputs/mini_sft_r16_all/`。仓库未包含这些权重。

```bash
python scripts/07_evaluate.py --backend hf --model models/Qwen3-0.6B \
  --adapter outputs/mini_sft_r16_all --exp_name mini_sft_r16_all_eval
```

## 框架版本

- PEFT 0.17.1
- TRL: 0.24.0
- Transformers: 4.57.6
- Pytorch: 2.8.0
- Datasets: 4.5.0
- Tokenizers: 0.22.2

## 引用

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
