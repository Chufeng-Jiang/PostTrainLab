**English** | [简体中文](./README_zh.md)

# PostTrainLab

**LLM post-training, preference alignment and efficient inference**

How much does preference optimization improve a model that already follows instructions? PostTrainLab studies this question on Chinese e-commerce support conversations. The [post-training experiments](post_training/README.md) compare supervised fine-tuning (SFT) with direct preference optimization (DPO) on the same 400 held-out cases.

## Post-training results

| Model | Training setup | Accuracy | Automatic resolution |
|---|---|---:|---:|
| Qwen3-8B | QLoRA SFT, rank 16 | 77.0% | 73.5% |
| Qwen3-8B | SFT + DPO, β = 0.1 | **81.5%** | **79.0%** |
| Qwen3-0.6B | LoRA SFT, rank 16 | 55.0% | 52.0% |
| Qwen3-0.6B | SFT + on-policy DPO + RPO | 54.2% | 51.5% |

Automatic resolution counts correct answers delivered without a human handoff across all test cases. The recorded 8B run gained **5.5 percentage points** over its SFT baseline. The 0.6B run finished 0.5 points below its baseline. The preference data and training recipes differ between these runs, so the comparison does not isolate model size.

See the [experiment summary](post_training/results/SUMMARY.md) for LoRA rank and target-layer ablations, DPO β sweeps and preference-label noise experiments.

## Start with post-training

Run the rule baseline from the repository root using Python 3.10+ and the included test set. This CPU check writes predictions and metrics to `post_training/results/`.

```bash
cd post_training
python scripts/07_evaluate.py --backend rule --exp_name quickstart_rule
```

For the full Qwen3-8B experiments, follow the [setup guide](post_training/README.md) and run these stages in order from `post_training/`. They rebuild datasets and write training outputs, so preserve any local experiment results you want to keep first.

```bash
bash scripts/run_all.sh data
bash scripts/run_all.sh base
bash scripts/run_all.sh ablation
bash scripts/run_all.sh dpo
bash scripts/run_all.sh report
```

## Repository layout

| Directory | Role |
|---|---|
| [post_training/](post_training/README.md) | Build and clean support data, train LoRA/QLoRA adapters, construct preference pairs, run DPO, analyze failures and merge weights. |
| [rag/](rag/README.md) | Run financial report QA independently with hybrid retrieval, reranking, abstention and citation checks. |
| [serving/](serving/README.md) | Quantize the merged support model, evaluate it on the original test set and route requests to vLLM or the report service via FastAPI. |
| [docs/](docs/) | Build the experiment report from saved results. |

Keep the modules side by side. Each has its own `requirements.txt`. Serving reads calibration examples and adapters from `post_training/` and draws load-test queries from both datasets.

## Environment

- Use Python 3.10 or later. The full experiments use Linux and one RTX 5090 with 32 GB of VRAM. On Windows, use WSL2 for the vLLM and bitsandbytes setup.
- Without an NVIDIA GPU, you can run the data pipeline, rule baseline, small-scale 0.6B experiments on Apple MPS or CPU, all retrieval experiments on CPU, and the gateway with mock backends.

## Experiment results and documentation

Run `python docs/build_doc.py` from the repository root. The script reads experiment data from each module’s `results/` and related directories and generates `项目文档.pdf`. It requires ReportLab and a Chinese font.

The report distinguishes RTX 5090 measurements, local measurements and mock results. Mock runs verify gateway behavior and cannot measure GPU performance.
