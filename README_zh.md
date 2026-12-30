[English](./README.md) | **简体中文**

# PostTrainLab

**大语言模型后训练、偏好对齐与高效推理**

模型经过监督微调（SFT）后，直接偏好优化（DPO）还能带来多少收益？PostTrainLab 以中文电商客服为场景，在同一组 400 条留出测试样本上比较不同的[后训练方案](post_training/README_zh.md)。

## 后训练实验结果

| 模型 | 训练方案 | 准确率 | 自动解决率 |
|---|---|---:|---:|
| Qwen3-8B | QLoRA SFT，秩 16 | 77.0% | 73.5% |
| Qwen3-8B | SFT + DPO，β = 0.1 | **81.5%** | **79.0%** |
| Qwen3-0.6B | LoRA SFT，秩 16 | 55.0% | 52.0% |
| Qwen3-0.6B | SFT + On-policy DPO + RPO | 54.2% | 51.5% |

自动解决率指全部测试样本中回答正确且无需转人工的比例。仓库记录的 8B 实验比对应的 SFT 基线提升了 **5.5 个百分点**，0.6B 实验则低了 0.5 个百分点。两组实验使用的偏好数据和训练配置不同，无法将差异单独归因于模型规模。

[实验汇总](post_training/results/SUMMARY.md)还列出了 LoRA 秩与目标层消融、DPO β 对比和偏好标签噪声实验。

## 从后训练开始

在仓库根目录使用 Python 3.10+ 运行规则基线。该步骤只需 CPU，直接读取已有测试集，将预测和指标写入 `post_training/results/`。

```bash
cd post_training
python scripts/07_evaluate.py --backend rule --exp_name quickstart_rule
```

如需复现完整的 Qwen3-8B 实验，请先按[后训练指南](post_training/README_zh.md)配置环境，再在 `post_training/` 下依次执行以下阶段。脚本会重建数据集并写入训练产物，请先备份需要保留的本地实验结果。

```bash
bash scripts/run_all.sh data
bash scripts/run_all.sh base
bash scripts/run_all.sh ablation
bash scripts/run_all.sh dpo
bash scripts/run_all.sh report
```

## 目录结构

| 目录 | 职责 |
|---|---|
| [post_training/](post_training/README_zh.md) | 构造并清洗客服数据，使用 LoRA 或 QLoRA 微调，构建偏好对，训练 DPO，分析失败案例，合并权重。 |
| [rag/](rag/README_zh.md) | 独立运行金融研报问答，支持混合检索、重排、拒答和引用校验。 |
| [serving/](serving/README_zh.md) | 量化合并后的客服模型，在原测试集上评估效果，通过 FastAPI 网关将请求路由至 vLLM 或研报服务。 |
| [docs/](docs/) | 从已有实验结果构建项目报告。 |

三个模块需保持同级，各自使用独立的 `requirements.txt`。推理部署模块从 `post_training/` 读取校准样本和适配器，压测时使用客服和研报两个模块的测试数据。

## 环境

- Python 3.10+；正式实验需要 Linux + 单卡 RTX 5090 32GB（vLLM / bitsandbytes 仅支持 Linux，Windows 请用 WSL2）。
- 无 NVIDIA GPU 也能运行：后训练模块的数据管线/规则基线/0.6B 小规模复现（Apple MPS 或 CPU）、研报检索模块的全部检索实验（CPU）、推理部署模块的网关 + mock 后端。

## 实验数据与文档

在仓库根目录运行 `python docs/build_doc.py`，脚本会从各模块的 `results/` 等目录读取实验数据，生成 `项目文档.pdf`。生成文档需要 ReportLab 和中文字体。

文档分别标注 RTX 5090 实测、本机实测和 mock 模拟结果。mock 数据用于验证网关逻辑，不能作为 GPU 性能指标。
