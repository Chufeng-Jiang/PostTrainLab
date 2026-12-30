**English** | [简体中文](./README_zh.md) · [PostTrainLab](../README.md)

# Qwen3 Post-Training and Preference Alignment for Customer Support

Compare LoRA and QLoRA configurations, then measure how DPO changes accuracy and automatic resolution on the same test set. Use the [serving module](../serving/README.md) to evaluate the merged model after quantization.

The platform handles over 5,000 daily inquiries about returns, exchanges, shipping, product specifications and complaints. The keyword engine resolves about 30–40% of unfamiliar phrasings automatically and sends the rest to human agents.

The goal is to resolve at least 70% of inquiries automatically with a 7B or 8B model while following policy, avoiding repetitive answers and reducing unnecessary transfers. Experiments cover supervised fine-tuning (SFT), LoRA ablations and direct preference optimization (DPO).

## Directory layout

```
post_training/
├── src/ecs/
│   ├── sop.py          # Single source of truth for 20 intents across six domains, policy values, products and separate train/test templates
│   ├── prompts.py      # Shared system prompt and chat template for training, inference and evaluation, with Qwen3 thinking disabled
│   ├── clean.py        # Mask PII, filter short replies, detect policy conflicts and remove exact and near duplicates with MinHash
│   ├── metrics.py      # Score accuracy, automatic resolution, satisfaction, repetition and escalation, with negation-aware checks for forbidden claims
│   ├── rule_bot.py     # Keyword baseline for common historical phrasings
│   ├── generation.py   # Hugging Face, vLLM with LoRA and OpenAI-compatible endpoints, including the serving module
│   └── io_utils.py
├── scripts/
│   ├── 00_convert_public.py   # Convert public data such as JDDC and product FAQs to Alpaca format
│   ├── 01_build_sft_data.py   # Expand SOP templates, merge public data and optionally paraphrase with GPT to build 12,000 raw examples and 400 held-out cases
│   ├── 02_clean_sft_data.py   # Keep about 5,600 SFT examples and report filtering counts by rule
│   ├── 03_train_sft.py        # TRL SFTTrainer and PEFT LoRA/QLoRA experiments with rank and target modules
│   ├── 04_gen_candidates.py   # Sample two or three SFT responses per query
│   ├── 05_build_pref_data.py  # Combine automatic scores and human review to form chosen/rejected pairs, with optional label noise
│   ├── 06_train_dpo.py        # TRL DPOTrainer with the SFT adapter as reference and single-GPU QLoRA
│   ├── 07_evaluate.py         # Evaluate rule, reference, hf, vllm and openai backends
│   ├── 08_badcase_analysis.py # Group failures into eight categories and compare fixes, regressions, wins, ties and losses
│   ├── 09_merge_lora.py       # Merge LoRA for vLLM deployment and AWQ/GPTQ quantization
│   ├── 10_summarize.py        # Summarize all runs in Markdown tables
│   └── run_all.sh             # Run all experiments or select data, base, ablation, dpo or report
├── configs/            # DeepSpeed ZeRO-2, Accelerate and LLaMA-Factory configurations
├── data/               # dataset_info.json lets LLaMA-Factory read sft/ and dpo/
└── results/            # Evaluation results and failure reports
```

## Quick start

Run the commands from `post_training/`.

```bash
conda create -n ecs python=3.10 -y && conda activate ecs
pip install -r requirements.txt
export BASE_MODEL=Qwen/Qwen3-8B        # Optional mirror in China: export HF_ENDPOINT=https://hf-mirror.com
                                       # Alternatively: modelscope download --model Qwen/Qwen3-8B --local_dir ./models/Qwen3-8B

# 1) Prepare data on CPU (about one minute)
python scripts/01_build_sft_data.py --n_raw 12000 --n_test 400
python scripts/02_clean_sft_data.py
python scripts/07_evaluate.py --backend rule --exp_name baseline_rule      # Production rule baseline

# 2) SFT with rank-16 QLoRA on one 24 GB GPU (about 1.5–2.5 hours)
python scripts/03_train_sft.py --qlora --lora_r 16 --target_modules q_proj,v_proj --exp_name sft_qlora_r16
python scripts/07_evaluate.py --backend vllm --adapter outputs/sft_qlora_r16 --exp_name sft_qlora_r16

# 3) DPO
python scripts/04_gen_candidates.py --adapter outputs/sft_qlora_r16 --n_queries 2500 --n 3
python scripts/05_build_pref_data.py --mode candidates --n_pairs 2000
python scripts/06_train_dpo.py --qlora --beta 0.1 --exp_name dpo_beta0.1
python scripts/07_evaluate.py --backend vllm --adapter outputs/dpo_beta0.1 --exp_name dpo_beta0.1

# 4) Analyze failures and summarize results
python scripts/08_badcase_analysis.py --pred results/preds_dpo_beta0.1.jsonl --compare results/preds_sft_qlora_r16.jsonl
python scripts/10_summarize.py
# Alternatively: bash scripts/run_all.sh [data|base|ablation|dpo|report]
```

Data preparation, cleaning, rule evaluation, synthetic preference generation (`--mode synthetic`) and failure analysis also run without a GPU.

### Small-scale reproduction with Qwen3-0.6B on Apple MPS or CPU

```bash
modelscope download --model Qwen/Qwen3-0.6B --local_dir models/Qwen3-0.6B
bash scripts/run_mini_mps.sh      # Zero-shot, ranks 4/16/64, all-linear and DPO beta/noise experiments (about 2.5 hours)
bash scripts/run_mini_dpo_v2.sh   # Address DPO overoptimization with on-policy pairs, a lower learning rate and RPO
```

On an M5 Pro, automatic resolution rose from 28.0% for rules to 52.0% for rank-16 SFT, 66.8% for rank-64 SFT and 75.0% for all-linear SFT. The first DPO run overoptimized on synthetic pairs and fell to 22.5%. On-policy pairs with RPO recovered to 51.5%, roughly matching rank-16 SFT with no net gain. See [results/SUMMARY.md](results/SUMMARY.md).

## Metrics

| Metric | Definition |
|---|---|
| Accuracy | Cover at least two thirds of the key policy points without forbidden claims or repetition. The checker accounts for negation. Cases requiring escalation must be transferred correctly. |
| Automatic resolution rate | Fraction of all cases answered correctly without a handoff. Escalated cases count as unresolved by automation. |
| Satisfaction | A 1–5 proxy score based on empathy, actionable steps, coverage, length and a repetition penalty. Use `--judge_model` for optional LLM scoring. |
| Repetition rate | Fraction of responses with a repeated 6-gram ratio above 0.3 or the same sentence at least three times. |

Training and test phrasings use **disjoint templates** in `sop.py` (`train_templates` and `test_templates`). The four challenge subsets cover expired policy windows (`beyond_window`), changes of mind (`multi_turn_change`), follow-up questions (`multi_turn_follow`) and required handoffs (`escalate`).

## Experiments

| Experiment | Variable | What to compare |
|---|---|---|
| LoRA rank | 4, 16, 64 | Loss, accuracy, VRAM and runtime |
| Target modules | `q_proj,v_proj` vs. all linear layers | Quality and training time |
| QLoRA vs. LoRA | 4-bit NF4 vs. bf16 | Accuracy loss and VRAM savings |
| SFT alone vs. SFT with DPO | Same test set | Accuracy, satisfaction, escalation and wins/ties/losses |
| DPO β | 0.05, 0.1, 0.5 | Preference strength, response diversity and overfitting |
| Preference noise | Flip 10%, 20% or 30% of labels | How DPO quality degrades as noise increases |
