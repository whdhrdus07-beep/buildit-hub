#!/usr/bin/env python3
"""data/worlds.json 의 태그를 월드당 1개로 정리한다.

크롤러(crawl_zepeto.py)가 태그를 하나만 만들지만, 예전에 여러 태그가 붙은 채로
저장된 데이터가 남아 있을 수 있어 한 번 돌려 정리한다. 이미 저장된 tags 는 점수
높은 순으로 정렬돼 있으므로 첫 번째만 남기고, '기타' 만 있던 월드는
크롤러의 기본값(감성·포토)으로 옮긴다.

실행:
    python3 crawler/normalize_single_tag.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "worlds.json"
FALLBACK = "감성·포토"


def main() -> int:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    worlds = data.get("worlds")
    if not isinstance(worlds, list) or not worlds:
        print("[error] worlds 배열이 없습니다.", file=sys.stderr)
        return 1

    changed = 0
    for world in worlds:
        tags = [t for t in (world.get("tags") or []) if t and t != "기타"]
        tag = tags[0] if tags else FALLBACK
        if world.get("tags") != [tag]:
            world["tags"] = [tag]
            changed += 1

    counts = Counter(world["tags"][0] for world in worlds)
    data["count"] = len(worlds)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[done] {OUT} · 월드 {len(worlds)}개 · 태그 정리 {changed}건")
    for name, n in counts.most_common():
        print(f"  {name}: {n}")
    print(f"  합계: {sum(counts.values())} (월드 수 {len(worlds)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
