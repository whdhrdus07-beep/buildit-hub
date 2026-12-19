#!/usr/bin/env python3
"""data/worlds.json 의 태그·제작 도구를 한 번 정리한다.

크롤러(crawl_zepeto.py)와 같은 분류 규칙(classify)으로 모든 월드의 태그를 다시
매겨 월드당 1개로 맞추고, 크롤러가 채우는 buildType(유니티/빌드잇/미확인)이 없는
예전 데이터에는 채워 넣는다. 새 테마(관광) 규칙을 이미 모아 둔 월드에도 적용할 때 쓴다.

실행:
    python3 crawler/normalize_single_tag.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "worlds.json"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from crawl_zepeto import (  # noqa: E402
    BUILD_TYPE_BY_MAP_TYPE,
    BUILD_UNKNOWN,
    FALLBACK,
    build_type_of,
    classify,
)


def map_type_of(world: dict) -> str:
    """저장된 zepetoMapType 이 없으면 playUrl 의 쿼리 키(new_world/custom)에서 읽는다."""
    stored = str(world.get("zepetoMapType") or "").strip().lower()
    if stored:
        return stored
    query = parse_qs(urlparse(str(world.get("playUrl") or "")).query)
    for key in list(query.keys()):
        if key.lower() in BUILD_TYPE_BY_MAP_TYPE:
            return key.lower()
    return ""


def main() -> int:
    data = json.loads(OUT.read_text(encoding="utf-8"))
    worlds = data.get("worlds")
    if not isinstance(worlds, list) or not worlds:
        print("[error] worlds 배열이 없습니다.", file=sys.stderr)
        return 1

    tag_changed = 0
    build_changed = 0
    for world in worlds:
        tags, _keywords = classify(world)
        tag = tags[0] if tags else FALLBACK
        if world.get("tags") != [tag]:
            world["tags"] = [tag]
            tag_changed += 1

        map_type = map_type_of(world)
        if map_type:
            build = build_type_of(map_type)
        else:
            current = world.get("buildType")
            build = current if current in ("유니티", "빌드잇", BUILD_UNKNOWN) else BUILD_UNKNOWN
        if world.get("buildType") != build:
            world["buildType"] = build
            build_changed += 1
        if map_type and world.get("zepetoMapType") != map_type:
            world["zepetoMapType"] = map_type

    counts = Counter(world["tags"][0] for world in worlds)
    builds = Counter(world.get("buildType") or BUILD_UNKNOWN for world in worlds)
    data["count"] = len(worlds)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[done] {OUT} · 월드 {len(worlds)}개 · 태그 정리 {tag_changed}건 · 제작 도구 채움 {build_changed}건")
    for name, n in counts.most_common():
        print(f"  {name}: {n}")
    print(f"  합계: {sum(counts.values())} (월드 수 {len(worlds)})")
    print("  제작 도구: " + " · ".join(f"{name} {n}" for name, n in builds.most_common()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
