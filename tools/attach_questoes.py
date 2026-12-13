#!/usr/bin/env python3
"""Distribui as questões de data/questoes.json (campo mod) pelos blocos da fila ss de data/curso.json.
Rodar depois de tools/build_curso.py:  python3 tools/attach_questoes.py"""
import json
from collections import defaultdict
cur = json.load(open("data/curso.json")); Q = json.load(open("data/questoes.json"))["questoes"]
bymod = defaultdict(list)
for q in Q: bymod[q["mod"]].append(q["id"])
blocks = defaultdict(list)
for b in cur["blocos"]:
    b["questoes"] = []
    if b["fila"] == "ss": blocks[b["aulas"][0]["mod"]].append(b)
for m, ids in bymod.items():
    for i, qid in enumerate(ids):
        if blocks.get(m): blocks[m][i % len(blocks[m])]["questoes"].append(qid)
json.dump(cur, open("data/curso.json", "w"), ensure_ascii=False, indent=1)
print("ok")
