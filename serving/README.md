**English** | [简体中文](./README_zh.md) · [PostTrainLab](../README.md)

# Quantization and Serving for Post-Trained Models

Load the LoRA adapter and calibration data from [post-training](../post_training/README.md). Compare response quality before and after quantization on the same support test set, then measure throughput, latency and GPU memory use.

The gateway serves both the customer support model and financial report RAG. The target workload is over 5,000 requests per day with a threefold peak on Singles’ Day. The goals are P95 latency below two seconds, stable operation at 32 concurrent requests, fallback during GPU overload and cached responses for popular questions.

## Architecture

```text
Client → FastAPI gateway (:9000)
  ├─ Per-user token bucket → prewarmed Redis or local LRU cache → return hits (<1 ms)
  ├─ Global limit for GPU-bound requests → HTTP 429 above the limit
  ├─ Intent routing
  │   ├─ Customer support → vLLM (AWQ-INT4, :8000)
  │   └─ Reports → retrieval (:8100) → abstain if constraints fail
  │                                  └─ otherwise send evidence to vLLM
  ├─ Timeout or open circuit (error rate >30% or P95 above SLO)
  │   └─ Smaller model (:8001, lower max_tokens) → canned reply and human handoff
  └─ JSONL logs (input/output tokens, latency, status), /stats (60 s), /metrics (Prometheus)
```

## Directory layout

```
serving/
├── gateway/        main.py(gateway) cache.py ratelimit.py router.py degrade.py(circuit breaker) metrics.py llm_client.py config.py
├── quant/quantize.py         # Calibrate on domain data for AWQ (AutoAWQ), GPTQ W4A16 or INT8 W8A8 (llm-compressor)
├── bench/
│   ├── load_test.py          # Test concurrency 1/4/8/16/32 and record QPS, P50/P95/P99, TTFT, tokens/s and VRAM
│   ├── kv_cache_calc.py      # Estimate KV cache memory with a GQA correction
│   ├── chaos_drill.py        # Simulate upstream errors, slow decoding, threefold bursts and hot queries
│   ├── summarize_quant.py    # Build a quantization comparison table
│   └── locustfile.py
├── mock/mock_llm_server.py   # OpenAI-compatible GPU-free mock with configurable latency and fault injection for gateway checks
├── scripts/  start_vllm.sh  run_quant_bench.sh  run_vllm_param_bench.sh  start_all.sh
└── configs/  gateway.yaml  prometheus.yml
```

## Quick start on Linux with a GPU

Run from `serving/`. The merge step reads the trained adapter from the adjacent customer support module.

```bash
pip install -r requirements.txt
# 1) Merge the customer support LoRA adapter and quantize the model
python ../post_training/scripts/09_merge_lora.py --adapter ../post_training/outputs/dpo_beta0.1 \
       --out models/qwen3-8b-cs-sft-dpo
bash scripts/run_quant_bench.sh            # Compare FP16/AWQ/GPTQ/INT8 on support test quality, speed and VRAM
# 2) Start services and run load tests
bash scripts/start_all.sh                  # vLLM, RAG, Redis and the gateway
python bench/load_test.py --target openai --url http://localhost:8000/v1 --stream --tag vllm_awq
python bench/load_test.py --target gateway --url http://localhost:9000 --hot_ratio 0.3 --tag gateway
bash scripts/run_vllm_param_bench.sh       # Compare max-num-seqs, prefix caching and chunked prefill
# 3) Failure drills on vLLM. High max_tokens and concurrency can trigger OOM. Use --max-num-seqs 1 for slow requests.
python bench/chaos_drill.py --primary_admin http://localhost:8000
```

## Test the gateway without a GPU

```bash
python mock/mock_llm_server.py --port 8000 --model_name cs-model --step_ms 12 --mean_out 60 &
python mock/mock_llm_server.py --port 8001 --model_name fallback-model --step_ms 8 --mean_out 40 &
REDIS_URL= uvicorn gateway.main:app --port 9000 &
python bench/chaos_drill.py
```

Mock latency is simulated. Use mock runs to verify circuit breaking, fallback, rate limiting and caching. **Only report GPU throughput, P95 latency and quantization comparisons from actual vLLM measurements.**
