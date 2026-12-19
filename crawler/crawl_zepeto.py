#!/usr/bin/env python3
"""빌드잇 허브 - 제페토 인기 크리에이터 월드 수집기.

제페토 웹(web.zepeto.me)이 실제로 쓰는 공개 API에서 인기 커스텀 월드를 모아
data/worlds.json 으로 저장한다. 표준 라이브러리만 사용하므로 별도 설치가 필요 없다.

실행:
    python3 crawler/crawl_zepeto.py
"""
from __future__ import annotations

import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "worlds.json"
KST = timezone(timedelta(hours=9))

API = "https://content-fgw.zepeto.io/wapi/map/popular-maps"
API_RECENT = "https://content-fgw.zepeto.io/wapi/map/recently-published-maps"
DETAIL = "https://web.zepeto.me/ko/detail/{map_id}"
# 제페토 앱 바로 플레이 딥링크 (웹 상세 페이지의 '플레이' 버튼이 쓰는 같은 스킴)
PLAY = "zepeto://home/menu/world?{map_type}={map_code}"
# popular-maps의 page 값은 목록 구간을 가리킨다. 0은 첫 20개, 1은 상위 60개, 2는 마지막 몇 개가 온다.
POPULAR_PAGES = (0, 1, 2)
# recently-published-maps는 보통 페이지네이션처럼 동작한다(한 페이지 50개).
RECENT_PAGES = (0, 1, 2)
SECTIONS = (
    ("popular_custom", API, POPULAR_PAGES),
    ("recently_published", API_RECENT, RECENT_PAGES),
)
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"
)

# 감성/장르 자동 분류 규칙. 앞쪽 규칙이 우선순위가 높다(= 점수가 같으면 앞 규칙).
# 관광은 감성·포토보다 앞에 둔다 — '한옥'처럼 두 테마에 걸리는 월드는 관광으로 가게.
CATEGORIES = [
    (
        "공포·미스터리",
        [
            "horror", "scary", "creepy", "ghost", "mystery", "mysterious", "backroom",
            "anomaly", "curse", "zombie", "escape", "abandoned", "hide and seek",
            "공포", "무서", "귀신", "유령", "괴담", "미스터리", "미스테리", "백룸",
            "좀비", "저주", "폐가", "탈출", "이상현상", "숨바꼭질", "심령", "공동묘지",
        ],
    ),
    (
        "점프·오비",
        [
            "jump", "jumping", "obby", "parkour", "obstacle", "climb", "lava", "tower",
            "race", "racing", "run", "dash", "maze",
            "점프", "오비", "파쿠르", "장애물", "등반", "타워", "아슬아슬", "달리기",
            "미로", "레이싱", "질주",
        ],
    ),
    (
        "관광",
        [
            "관광", "관광지", "관광형", "명소", "랜드마크", "박물관", "미술관",
            "한옥", "한옥마을", "전통마을", "민속촌", "문화재", "유적", "시티투어",
            "여행", "투어", "트래킹", "탐험", "지역",
            "제주", "서울", "부산", "경주", "전주", "강릉", "당진", "충남",
            "목포", "안동", "울산", "여수", "속초",
            "tour", "tourism", "tourist", "sightseeing", "travel", "trip", "destination",
            "landmark", "museum", "hanok", "heritage", "traditional village", "folk village",
            "korea", "korean", "seoul", "busan", "jeju",
        ],
    ),
    (
        "감성·포토",
        [
            "photo", "aesthetic", "pastel", "dream", "dreamy", "dreamcore", "cozy",
            "cafe", "garden", "flower", "sunset", "sunrise", "night", "star", "starry",
            "sky", "cloud", "liminal", "mood", "quiet", "gallery", "studio", "view",
            "ocean", "beach", "forest", "rain", "winter", "christmas",
            "포토", "감성", "파스텔", "드림", "아늑", "카페", "정원", "꽃", "노을",
            "밤", "별", "하늘", "구름", "리미널", "무드", "갤러리", "스튜디오",
            "바다", "해변", "숲", "비", "겨울", "크리스마스", "빈티지",
        ],
    ),
    (
        "일상·롤플레이",
        [
            "role", "roleplay", "rp", "house", "home", "room", "school", "class",
            "wedding", "party", "dorm", "apartment", "office", "store", "shop",
            "mall", "market", "city", "town", "village", "restaurant", "bakery",
            "family", "idol", "simulator", "hospital", "convenience",
            "롤플레이", "상황극", "일상", "하우스", "집", "방", "학교", "교실",
            "웨딩", "결혼", "파티", "기숙사", "아파트", "회사", "편의점", "마트",
            "도시", "마을", "식당", "베이커리", "가족", "아이돌", "시뮬레이터",
            "병원", "카페", "샵",
        ],
    ),
]
# 한 월드는 태그를 딱 하나만 갖는다(같은 맵이 여러 태그에 겹쳐 들어가지 않게).
# 키워드가 하나도 안 걸리는 월드는 허브 성격에 맞춰 감성·포토로 둔다.
FALLBACK = "감성·포토"

# 제작 도구 구분 — 제페토 월드 API의 mapType 으로 판별한다.
#   new_world : 월드 ID가 역도메인(com.xxx.yyy)이고 minVersion(예: 4.19.000)이 붙는다.
#               ZEPETO Studio 월드 콘솔(World SDK·Unity)로 만든 유니티 월드.
#   custom    : 8자리 월드 코드(예: 49522AAD)와 월드 코드 안내가 붙는다.
#               PC '빌드잇' 앱에서 만든 빌드잇 월드.
BUILD_TYPE_BY_MAP_TYPE = {
    "new_world": "유니티",
    "custom": "빌드잇",
}
BUILD_UNKNOWN = "미확인"


def build_type_of(map_type: str | None) -> str:
    """제페토 mapType -> 제작 도구(유니티/빌드잇/미확인)."""
    return BUILD_TYPE_BY_MAP_TYPE.get(str(map_type or "").lower(), BUILD_UNKNOWN)

# 카드 배지로 보여 줄 세부 키워드 (앞에서부터 최대 3개)
KEYWORDS = [
    ("드림코어", ["dreamcore", "dream core", "드림코어", "dreamy", "dream"]),
    ("리미널", ["liminal", "리미널", "backroom", "백룸"]),
    ("포토존", ["photo", "포토", "gallery", "갤러리", "studio", "스튜디오"]),
    ("카페", ["cafe", "카페", "coffee", "커피"]),
    ("학교", ["school", "학교", "교실", "class"]),
    ("크리스마스", ["christmas", "크리스마스", "winter", "겨울", "snow", "눈"]),
    ("할로윈", ["halloween", "할로윈", "witch", "마녀"]),
    ("한옥", ["hanok", "한옥", "korea", "한국"]),
    ("웨딩", ["wedding", "웨딩", "결혼"]),
    ("파티", ["party", "파티", "club", "클럽"]),
    ("숨바꼭질", ["hide and seek", "hide", "숨바꼭질"]),
    ("탈출", ["escape", "탈출", "maze", "미로"]),
    ("오비", ["obby", "parkour", "파쿠르", "장애물"]),
    ("아이돌", ["idol", "아이돌", "kpop", "k-pop"]),
    ("바다", ["ocean", "beach", "바다", "해변", "sea"]),
    ("밤", ["night", "밤", "midnight", "자정"]),
    ("꽃", ["flower", "꽃", "garden", "정원"]),
]
NEW_DAYS = 7  # 최근 공개된 월드에 신규 배지를 붙이는 기준
# 카드 호버 슬라이드에 쓸 스크린샷은 최대 4장만 (앞에서부터)
MAX_SCREENSHOTS = 4
# recently-published 목록은 한 제작자가 여러 개를 한꺼번에 올리는 경우가 많아
# 같은 제작자 월드를 최대 3개까지만 담아 목록이 한 사람으로 채워지지 않게 한다.
RECENT_PER_CREATOR = 3


def now_kst() -> datetime:
    return datetime.now(KST)


def fetch_page(api: str, page: int, tries: int = 3) -> list[dict]:
    """한 페이지를 가져온다. 실패하면 잠시 쉬었다 다시 시도한다."""
    query = urlencode(
        {"language": "ko", "page": page, "region": "KR", "mapType": "custom"}
    )
    url = f"{api}?{query}"
    last_error: Exception | None = None
    for attempt in range(1, tries + 1):
        req = Request(
            url,
            headers={
                "Accept": "application/json",
                "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8",
                "User-Agent": UA,
                "Referer": "https://web.zepeto.me/ko",
            },
        )
        try:
            with urlopen(req, timeout=30) as res:
                body = json.loads(res.read().decode("utf-8"))
            if not body.get("isSuccess"):
                raise ValueError(f"API 오류: {body.get('message')} ({body.get('errorCode')})")
            return body.get("maps") or []
        except (HTTPError, URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
            last_error = exc
            print(f"[warn] {api.split('/')[-1]} page {page} 시도 {attempt} 실패: {exc}", file=sys.stderr)
            if attempt < tries:
                time.sleep(2 * attempt)
    raise RuntimeError(f"{api.split('/')[-1]} page {page} 수집 실패: {last_error}")


def text_of(world: dict) -> str:
    parts = [world.get("mapName"), world.get("summary"), world.get("description")]
    return " ".join(str(p) for p in parts if p).lower()


def matcher(word: str) -> re.Pattern[str]:
    """영문 키워드는 단어 경계로, 한글 키워드는 그대로 찾는다.

    'rp'가 'sharp'에 걸리거나 'run'이 'running'에 걸리는 오분류를 막는다.
    """
    if re.fullmatch(r"[a-z0-9&' .\-]+", word):
        return re.compile(r"(?<![a-z0-9])" + re.escape(word) + r"(?![a-z0-9])")
    return re.compile(re.escape(word))


CATEGORY_MATCHERS = [
    (name, [matcher(w) for w in words]) for name, words in CATEGORIES
]
KEYWORD_MATCHERS = [
    (label, [matcher(w) for w in words]) for label, words in KEYWORDS
]


def classify(world: dict) -> tuple[list[str], list[str]]:
    """(카테고리 1개짜리 목록, 세부 키워드 목록)을 돌려준다.

    점수가 가장 높은 카테고리 하나만 고른다(같으면 규칙 순서가 앞선 쪽).
    """
    haystack = text_of(world)
    best: tuple[int, int, str] | None = None
    for idx, (name, patterns) in enumerate(CATEGORY_MATCHERS):
        hits = sum(1 for p in patterns if p.search(haystack))
        if hits and (best is None or hits > best[0]):
            best = (hits, idx, name)
    tags = [best[2] if best else FALLBACK]
    keywords = [
        label for label, patterns in KEYWORD_MATCHERS if any(p.search(haystack) for p in patterns)
    ]
    return tags, keywords[:4]


def iso(ts) -> str | None:
    if not ts:
        return None
    try:
        return datetime.fromtimestamp(int(ts), KST).isoformat(timespec="seconds")
    except (TypeError, ValueError, OSError):
        return None


def screenshots_of(world: dict) -> list[str]:
    """카드 슬라이드용 스크린샷 URL 목록. (API: mapScreenshot = w642, mapScreenshotWide = w1200)"""
    shots = world.get("mapScreenshot") or []
    if not isinstance(shots, list):
        return []
    out: list[str] = []
    for url in shots:
        if isinstance(url, str) and url.startswith("https://") and url not in out:
            out.append(url)
    return out[:MAX_SCREENSHOTS]


def normalize(world: dict, section: str) -> dict:
    tags, keywords = classify(world)
    summary = " ".join(str(world.get("summary") or "").split())
    description = " ".join(str(world.get("description") or "").split())
    published_at = iso(world.get("publishedTime"))
    map_type = world.get("mapType") or "custom"
    map_code = world.get("mapCode") or ""
    recent = False
    if published_at:
        try:
            recent = datetime.fromisoformat(published_at) >= now_kst() - timedelta(days=NEW_DAYS)
        except ValueError:
            recent = False
    return {
        "mapId": world.get("mapId"),
        "mapCode": world.get("mapCode"),
        "mapName": " ".join(str(world.get("mapName") or "").split()),
        "creatorName": world.get("creatorName") or "",
        "summary": summary,
        "description": description,
        "like": world.get("like"),
        "likePercent": world.get("like"),
        "hate": world.get("hate"),
        "visitors": world.get("visitors"),  # 누적(전체) 방문수
        "visitCount": world.get("visitors"),
        "recentVisitors": world.get("recentVisitors"),
        "isNew": bool(world.get("isNew")),
        "isRecent": recent,
        "mapThumbnail": world.get("mapThumbnail")
        or world.get("mapThumbnailWide")
        or world.get("mapThumbnailOriginal")
        or "",
        "screenshots": screenshots_of(world),
        "sourceSection": section,
        "zepetoMapType": map_type,
        "buildType": build_type_of(map_type),
        "url": DETAIL.format(map_id=world.get("mapId")),
        # 카드 클릭 → 상세 페이지가 아니라 제페토 앱에서 그 월드를 바로 연다.
        "playUrl": PLAY.format(map_type=map_type, map_code=map_code) if map_code else "",
        "tags": tags,
        "keywords": keywords,
        "publishedAt": published_at,
        "createdAt": iso(world.get("createdTime")),
    }


def main() -> int:
    worlds: dict[str, dict] = {}
    failures: list[str] = []
    seen_sections: list[str] = []
    recent_by_creator: dict[str, int] = {}
    for section, api, pages in SECTIONS:
        for page in pages:
            try:
                maps = fetch_page(api, page)
            except RuntimeError as exc:
                failures.append(str(exc))
                print(f"[warn] {exc}", file=sys.stderr)
                continue
            print(f"[info] {section} page {page}: {len(maps)}개")
            if maps and section not in seen_sections:
                seen_sections.append(section)
            for raw in maps:
                map_id = raw.get("mapId")
                if not map_id:
                    continue
                item = normalize(raw, section)
                old = worlds.get(map_id)
                if old is not None:
                    # 이미 담긴 월드는 신규 신호나 더 채워진 설명이 있을 때만 교체한다.
                    if (item["isNew"] and not old["isNew"]) or (
                        not old["description"] and item["description"]
                    ):
                        worlds[map_id] = item
                    continue
                if section == "recently_published":
                    creator = item["creatorName"] or item["mapId"]
                    if recent_by_creator.get(creator, 0) >= RECENT_PER_CREATOR:
                        continue
                    recent_by_creator[creator] = recent_by_creator.get(creator, 0) + 1
                worlds[map_id] = item

    if not worlds:
        print("[error] 수집된 월드가 없습니다. 기존 파일을 그대로 둡니다.", file=sys.stderr)
        return 1

    items = sorted(
        worlds.values(),
        key=lambda w: (w.get("like") or 0, w.get("recentVisitors") or 0),
        reverse=True,
    )
    payload = {
        "updatedAt": now_kst().isoformat(timespec="seconds"),
        "count": len(items),
        "source": "zepeto popular-maps + recently-published-maps (mapType=custom, region=KR, language=ko)",
        "sections": seen_sections,
        "failedPages": failures,
        "worlds": items,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(OUT)
    print(f"[done] {OUT} · {len(items)}개 · {payload['updatedAt']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
