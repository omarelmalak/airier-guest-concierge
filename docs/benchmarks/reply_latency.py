"""Latency benchmark for Airier reply routes (no DB, no Twilio).

Run from worker/: doppler run -- .venv/bin/python ../docs/benchmarks/reply_latency.py
Uses the Gemini import output in backend/public/gemini-summaries/ as the property corpus.
"""
import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

REPO = str(Path(__file__).resolve().parents[2])
sys.path.insert(0, f"{REPO}/worker")

import cohere  # noqa: E402

from app.services.cohere_embedder import CohereEmbedder  # noqa: E402
from app.services.google_translate_localizer import GoogleTranslateLocalizer  # noqa: E402
from app.services.knowledge_ranker import build_context, rank_by_similarity  # noqa: E402
from app.services.llm_client import LLMClient  # noqa: E402

N = int(os.environ.get("BENCH_N", "15"))

consts = open(f"{REPO}/backend/app/services/airbnb/import_constants.rb").read()
feature_names = dict(re.findall(r'id: "([0-9a-f-]{36})", name: "([^"]+)"', consts))
category_names = dict(re.findall(r'id: "([0-9a-f-]{36})",\s*name: "([^"]+)"', consts))

summary = json.load(open(f"{REPO}/backend/public/gemini-summaries/airbnb_1015859480213985901.json"))
rows = []
for r in summary["knowledge_category_features"]:
    name = feature_names[r["feature_id"]]
    rows.append({
        "source": "feature",
        "feature_name": name,
        "category_name": category_names.get(r["knowledge_category_id"], "Property"),
        "description": r["description"],
        "doc": f"{name}: {r['description']}",
    })
for r in summary.get("property_knowledge_categories", []):
    cat = category_names.get(r["knowledge_category_id"], "Property")
    rows.append({
        "source": "freeform",
        "feature_name": None,
        "category_name": cat,
        "description": r["description"],
        "doc": f"{cat} additional info: {r['description']}",
    })

co = cohere.ClientV2(api_key=os.environ["COHERE_API_KEY"])
doc_resp = co.embed(
    texts=[r["doc"] for r in rows],
    model="embed-multilingual-v3.0",
    input_type="search_document",
    embedding_types=["float"],
)
for r, e in zip(rows, doc_resp.embeddings.float_):
    r["embedding"] = e

print(f"corpus rows: {len(rows)}  (N={N} per measurement)")

embedder = CohereEmbedder()
localizer = GoogleTranslateLocalizer()

knowledge_qs = [
    "Is there wifi?", "Can I bring my dog?", "How much is parking?", "Is there a gym?",
    "What's there to do nearby?", "Do you have extra blankets?", "Is there a TV?",
    "Is there AC in the room?", "Where can I work on my laptop?", "Are towels provided?",
    "Is there a first aid kit?", "Is heating available?", "Any museums close by?",
    "Can I bring two cats?", "Is breakfast included?",
]
general_qs = [
    "Hi!", "Thanks so much!", "What's the weather like this week?", "Tell me a joke",
    "Good morning", "Can you help me?", "What time is it in Paris?", "Who won the game last night?",
    "Ok great", "Bye!", "How are you?", "Recommend a good book", "What's 2+2?",
    "Is it going to rain?", "Have a nice day",
]
host_answer = (
    "Go to the chute at the end of the hall, choose recycling, compost or regular, "
    "and wait for the green light before opening it."
)
exact_en = ["How do I throw away the trash?"] * N
exact_fr = ["Comment jeter les ordures ?"] * N


def timed(fn):
    t = time.perf_counter()
    out = fn()
    return (time.perf_counter() - t) * 1000, out


def pct(xs, p):
    xs = sorted(xs)
    k = (len(xs) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def summarize(label, xs):
    print(f"{label:<38} p50={pct(xs, .5):7.0f} ms  p95={pct(xs, .95):7.0f} ms  mean={statistics.mean(xs):7.0f} ms  n={len(xs)}")


embed_ms, rank_ms, know_llm_ms, gen_llm_ms = [], [], [], []
know_total, gen_total = [], []
ctx_lines = []

for q in (knowledge_qs * ((N // len(knowledge_qs)) + 1))[:N]:
    e_ms, qv = timed(lambda: embedder.embed_query(q))
    r_ms, ctx = timed(lambda: build_context(rank_by_similarity(qv, rows)))
    l_ms, _ = timed(lambda: LLMClient.for_property_knowledge(ctx).generate(messages=[{"role": "user", "content": q}]))
    time.sleep(4.5)
    embed_ms.append(e_ms); rank_ms.append(r_ms); know_llm_ms.append(l_ms)
    know_total.append(e_ms + r_ms + l_ms)
    ctx_lines.append(ctx.count("\n- ") + ctx.startswith("- "))

for q in (general_qs * ((N // len(general_qs)) + 1))[:N]:
    e_ms, qv = timed(lambda: embedder.embed_query(q))
    r_ms, _ = timed(lambda: rank_by_similarity(qv, rows))
    l_ms, _ = timed(lambda: LLMClient.for_conversation().generate(messages=[{"role": "user", "content": q}]))
    time.sleep(4.5)
    embed_ms.append(e_ms); rank_ms.append(r_ms); gen_llm_ms.append(l_ms)
    gen_total.append(e_ms + r_ms + l_ms)

exact_en_total, exact_fr_total = [], []
for q in exact_en:
    e_ms, qv = timed(lambda: embedder.embed_query(q))
    t_ms, _ = timed(lambda: localizer.localize_answer(q, host_answer))
    exact_en_total.append(e_ms + t_ms)
for q in exact_fr:
    e_ms, qv = timed(lambda: embedder.embed_query(q))
    t_ms, fr = timed(lambda: localizer.localize_answer(q, host_answer))
    exact_fr_total.append(e_ms + t_ms)

print()
print("Components")
summarize("Cohere query embed", embed_ms)
summarize("Rank + build_context (Python)", rank_ms)
summarize("Gemini, knowledge path", know_llm_ms)
summarize("Gemini, general path", gen_llm_ms)
print()
print("End-to-end per route (excludes DB fetch + Twilio send)")
summarize("Exact (same language)", exact_en_total)
summarize("Exact (French -> translated)", exact_fr_total)
summarize("Knowledge", know_total)
summarize("General", gen_total)
print()
print(f"avg context bullets on knowledge path: {statistics.mean(ctx_lines):.1f}")
print(f"sample French reply: {fr}")
