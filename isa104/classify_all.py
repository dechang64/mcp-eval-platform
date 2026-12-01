# -*- coding: utf-8 -*-
"""Mutually-exclusive taxonomy for all 207 ISA104 group projects.

Primary axis: 10 disjoint application-domain classes (C1..C10).
Cross-cutting axis: 5 non-exclusive tags used to pick representative cases.

Run:  python classify_all.py
Out:  _classification.json  + console statistics
"""
import json
import pathlib
import re
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
records = json.loads((HERE / "_all_projects.json").read_text(encoding="utf-8"))
BY_G = {r["g"]: r for r in records}

# --- 10 disjoint primary classes -------------------------------------------
CLASSES = {
    "C1": {
        "name": "学科教练 · Step-by-Step Tutor",
        "en": "Subject / programming / maths tutor that guides instead of answering",
        "groups": [4, 19, 20, 31, 32, 36, 40, 42, 43, 45, 49, 52, 62, 66, 67, 76,
                   80, 81, 82, 87, 91, 93, 99, 103, 106, 120, 123, 128, 141, 142,
                   148, 161, 162, 163, 164, 167, 169, 185, 188, 190, 193, 199],
    },
    "C2": {
        "name": "官方文档解读 · Brief / Handbook / Rules",
        "en": "Grounded Q&A over official documents, briefs, rubrics, regulations",
        "groups": [9, 15, 16, 17, 24, 61, 70, 100, 110, 170, 178, 179, 182,
                   192, 197, 198, 200],
    },
    "C3": {
        "name": "学术写作与语言考试 · EAP / Writing / IELTS",
        "en": "Academic writing, citation, paper reading, language & exam coaching",
        "groups": [2, 13, 14, 28, 29, 33, 35, 53, 54, 55, 56, 58, 60, 63, 64,
                   68, 71, 79, 83, 88, 104, 112, 118, 140, 154, 156, 177, 187, 203],
    },
    "C4": {
        "name": "学习规划与协作管理 · Planning / Task Breakdown",
        "en": "Study plans, revision schedules, assignment & group-work breakdown",
        "groups": [12, 26, 30, 34, 44, 50, 75, 77, 89, 90, 96, 97, 107, 114,
                   130, 138, 139, 172, 183, 184, 191, 195],
    },
    "C5": {
        "name": "校园生活与行政导航 · Campus / Admin / Onboarding",
        "en": "Campus FAQ, maps, dorm, logistics, administrative procedures",
        "groups": [8, 23, 27, 38, 39, 51, 69, 85, 92, 102, 111, 122, 125, 127,
                   132, 134, 136, 137, 143, 144, 145, 147, 149, 158, 166, 168,
                   173, 186, 196],
    },
    "C6": {
        "name": "升学 / 职业 / 专业路径 · Progression & Careers",
        "en": "Master's applications, careers, major choice, 2+2 / 4+0, visa",
        "groups": [3, 6, 10, 22, 46, 57, 59, 72, 73, 115, 124, 133, 153, 159,
                   165, 174, 175, 176, 180, 181, 194],
    },
    "C7": {
        "name": "健康 / 心理 / 营养 · High-Risk Wellbeing",
        "en": "Nutrition, fitness, symptoms, mental health, dietary tracking",
        "groups": [5, 18, 21, 41, 47, 84, 94, 116, 119, 126, 135, 150, 157],
    },
    "C8": {
        "name": "个人数据自动化 · Mail / Grades / Finance / Schedule",
        "en": "Agents touching real accounts, grades, money, location or timetable",
        "groups": [101, 108, 109, 121, 131, 146, 204, 205],
    },
    "C9": {
        "name": "生活 / 旅行 / 兴趣创意 · Everyday & Creative",
        "en": "Travel, cooking, games, astronomy, non-campus everyday decisions",
        "groups": [1, 25, 74, 78, 95, 98, 105, 113, 151, 152, 201, 202],
    },
    "C10": {
        "name": "一体化 / 通用 / 元层与信息缺失 · Cross-cutting & Meta",
        "en": "All-purpose agents, meta tools, research-method helpers, blank submissions",
        "groups": [7, 11, 37, 48, 65, 86, 117, 129, 155, 160, 171, 189, 206, 207],
    },
}

# --- Cross-cutting tags (non-exclusive) ------------------------------------
# T-QUALITY is derived by objective rules, not hand-picked: a group is flagged
# when the submission needs extra checking on the day (blank / placeholder /
# misaligned fields / very short description).
QUALITY_AUTO = set()
for r in records:
    t = r["title"].strip()
    low = t.lower()
    if not r["desc"].strip() or not t:
        QUALITY_AUTO.add(r["g"])
    if re.match(r"^1\.?\s*(title|name|project|brief)", low) or "name of the ai agent" in low:
        QUALITY_AUTO.add(r["g"])
    if re.search(r"\d{7}", t) or "@" in t or len(t) > 108:
        QUALITY_AUTO.add(r["g"])
    if 0 < r["desc_len"] < 400:
        QUALITY_AUTO.add(r["g"])

TAGS = {
    "T-PLATFORM": ("偏离 XIPU AI / 自建技术栈",
                   [3, 27, 35, 64, 68, 74, 90, 95, 101, 109, 126, 146, 165, 204, 205]),
    "T-HIGHRISK": ("心理 / 医疗 / 慢病 / 安全高风险",
                   [5, 21, 41, 47, 48, 84, 94, 116, 119, 126, 135, 150, 151, 157, 179]),
    "T-DATA": ("真实账号 / 成绩 / 财务 / 位置 / 画像",
               [3, 27, 37, 101, 102, 108, 109, 121, 131, 146, 181, 204, 205]),
    "T-QUALITY": ("提交质量异常：空白 / 占位 / 字段错位 / 极短（脚本判定）",
                  sorted(QUALITY_AUTO)),
    "T-MATURE": ("正面样板：来源 / 基线 / 失败记录 / 授权退路",
                 [15, 17, 32, 43, 72, 83, 88, 98, 120, 123, 125, 163, 170,
                  184, 197, 205]),
}

# --- Integrity checks -------------------------------------------------------
all_groups = [g for c in CLASSES.values() for g in c["groups"]]
dupes = [g for g, n in Counter(all_groups).items() if n > 1]
missing = [g for g in range(1, 208) if g not in set(all_groups)]
extra = [g for g in all_groups if g not in BY_G]
print("total assigned:", len(all_groups), "unique:", len(set(all_groups)))
print("duplicates:", dupes)
print("missing:", missing)
print("out of range:", extra)
assert len(all_groups) == 207 and not dupes and not missing and not extra

group_to_class = {g: code for code, c in CLASSES.items() for g in c["groups"]}
group_to_tags = defaultdict(list)
for tag, (_, gs) in TAGS.items():
    for g in gs:
        assert g in BY_G, (tag, g)
        group_to_tags[g].append(tag)

out = {
    "classes": CLASSES,
    "tags": {k: {"name": v[0], "groups": v[1]} for k, v in TAGS.items()},
    "group_to_class": group_to_class,
    "group_to_tags": {str(g): group_to_tags[g] for g in range(1, 208)},
}
(HERE / "_classification.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

# --- Statistics -------------------------------------------------------------
print("\n=== 主类分布 ===")
for code, c in CLASSES.items():
    labs = Counter(BY_G[g]["lab"] for g in c["groups"])
    spread = ",".join(f"L{k}:{v}" for k, v in sorted(labs.items()))
    print(f"{code:4s} {c['name'][:22]:24s} n={len(c['groups']):3d} "
          f"({len(c['groups'])/207*100:4.1f}%)  {spread}")
print("\n=== 横切标签 ===")
for tag, (name, gs) in TAGS.items():
    print(f"{tag:12s} {name:28s} n={len(gs):3d}")
print("\n=== 各 Lab 主类分布 ===")
for lab in range(1, 13):
    c = Counter(group_to_class[r["g"]] for r in records if r["lab"] == lab)
    print(f"Lab {lab:2d}: " + "  ".join(f"{k}={v}" for k, v in sorted(c.items())))
print("\n=== 描述质量 ===")
print("blank desc:", [r["g"] for r in records if not r["desc"]])
print("blank title:", sum(1 for r in records if not r["title"]))
print("desc < 400 chars:", sum(1 for r in records if 0 < r["desc_len"] < 400))
print("desc > 2000 chars:", [r["g"] for r in records if r["desc_len"] > 2000])
print("\n=== 10 个代表组的标签 ===")
for g in [32, 17, 83, 114, 147, 153, 126, 205, 98, 37]:
    print(f"G{g:3d} {group_to_class[g]}  " +
          (" / ".join(group_to_tags[g]) if group_to_tags[g] else "(no tag)"))
print("\nT-QUALITY groups:", sorted(QUALITY_AUTO))
