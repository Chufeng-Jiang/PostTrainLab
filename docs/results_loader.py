"""读取三个模块 results/ 下的实测结果，供文档填表；缺失时返回占位符，避免任何“编造数字”。"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POST_TRAINING_DIR = os.path.join(ROOT, "post_training")
RAG_DIR = os.path.join(ROOT, "rag")
SERVING_DIR = os.path.join(ROOT, "serving")
TODO = "【待实测】"


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def pct(x, nd=1):
    return TODO if x is None else f"{x * 100:.{nd}f}%"


def num(x, nd=2):
    return TODO if x is None else f"{x:.{nd}f}"


# ---------------- post_training
def p1_metrics(exp):
    return load(os.path.join(POST_TRAINING_DIR, "results", f"metrics_{exp}.json"))


def p1_overall(exp, key):
    m = p1_metrics(exp)
    return None if not m else m["overall"].get(key)


def p1_subset(exp, sub):
    m = p1_metrics(exp)
    return None if not m else m["by_subset"].get(sub, {}).get("accuracy")


def p1_train(exp):
    return load(os.path.join(POST_TRAINING_DIR, "outputs", exp, "train_summary.json"))


def p1_clean():
    return load(os.path.join(POST_TRAINING_DIR, "data", "sft", "clean_stats.json")) or {}


def p1_build():
    return load(os.path.join(POST_TRAINING_DIR, "data", "raw", "build_stats.json")) or {}


def p1_badcase(exp):
    return load(os.path.join(POST_TRAINING_DIR, "results", f"badcase_{exp}.json"))


# ---------------- rag
def p2(name):
    return load(os.path.join(RAG_DIR, "results", name))


# ---------------- serving
def p3(name):
    return load(os.path.join(SERVING_DIR, "results", name))


def p3_row(name, concurrency):
    """取某份压测结果中指定并发的那一行。"""
    lt = p3(name) or {}
    for r in lt.get("rows", []):
        if r.get("concurrency") == concurrency:
            return r
    return {}
