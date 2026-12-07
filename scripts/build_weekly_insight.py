# -*- coding: utf-8 -*-
"""
生成指定周次的个人心得周刊骨架（精华周刊 + 灵感行动双模块）。
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(r"D:\反重力\personal-insight-planet")
WEEKLIES_DIR = ROOT / "weeklies"


def get_week_span(week_arg: str = "") -> tuple[str, datetime, datetime]:
    if week_arg:
        y_str, w_str = week_arg.split("-W")
        monday = datetime.fromisocalendar(int(y_str), int(w_str), 1)
    else:
        now = datetime.now()
        y, w, _ = now.isocalendar()
        monday = datetime.fromisocalendar(y, w, 1)
    sunday = monday + timedelta(days=6)
    y, w, _ = monday.isocalendar()
    return f"{y}-W{w:02d}", monday, sunday


def build_weekly_markdown(week_id: str, monday: datetime, sunday: datetime) -> str:
    return f"""# 个人心得星球周刊 · {week_id}（{monday.strftime('%Y-%m-%d')} ~ {sunday.strftime('%Y-%m-%d')}）

> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}

---

## 一、精华周刊（认知与沉淀）

### 1.1 本周核心洞察
- 待补充本周高价值心得与观点演变。

### 1.2 主题聚类与金句沉淀
- **主题标签**：待聚类
- **金句摘录**：待提炼

---

## 二、灵感行动（转化与推进）

### 2.1 可落地行动 / 选题启发
- [ ] 待整理本周心得衍生出的具体动作或内容灵感。

### 2.2 待验证问题与下周关注点
- 待记录下周继续观察或验证的问题。
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="生成个人心得周刊模板")
    parser.add_argument("--week", default="", help="周次，如 2026-W49，默认本周")
    parser.add_argument("--overwrite", action="store_true", help="若已存在则覆盖")
    args = parser.parse_args()

    WEEKLIES_DIR.mkdir(parents=True, exist_ok=True)
    week_id, monday, sunday = get_week_span(args.week)
    out_path = WEEKLIES_DIR / f"{week_id}.md"
    if out_path.exists() and not args.overwrite:
        print(f"[INFO] 周刊已存在，未覆盖：{out_path}")
        return 0
    out_path.write_text(build_weekly_markdown(week_id, monday, sunday), encoding="utf-8")
    print(f"[PASS] 已生成周刊：{out_path}")
    return 0


if __name__ == "__main__":
    main()
