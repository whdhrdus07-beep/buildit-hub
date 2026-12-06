# Buildit Hub · 제페토 크리에이터 작업실

제페토 빌드잇(Build it) 크리에이터를 위한 개인 작업실 웹앱입니다.
인기·신규 크리에이터 월드를 매일 자동으로 모아 감성 레퍼런스로 보여 주고,
맵 아이디어 보드와 맵별 수정 체크리스트를 이 브라우저에 저장합니다.

- 라이브: https://whdhrdus07-beep.github.io/buildit-hub/
- 만든 날: 2026-12-06

## 화면

| 탭 | 하는 일 |
| --- | --- |
| 🌫️ 오늘의 감성 월드 | `data/worlds.json`을 읽어 카드로 보여 줍니다. 장르 필터(전체 / ★ 저장됨 / 감성·포토 / 공포·미스터리 / 일상·롤플레이 / 점프·오비)와 월드명·제작자·키워드 검색, 카드별 ★ 저장과 레퍼런스 메모. |
| 🗺️ 맵 아이디어 보드 | 아이디어 → 구상중 → 제작중 → 완성 네 칸 보드. 추가·수정·삭제, 카드에서 상태 바로 바꾸기. |
| 🛠️ 맵 수정 메모 | 맵 이름·우선순위(급함/보통/나중)·내용으로 체크리스트 추가. 완료 체크, 삭제, 미완료/전체 필터. |

헤더의 `백업 내보내기`는 저장·메모·아이디어·수정 메모를 JSON 한 파일로 내려받고,
`가져오기`는 그 파일로 현재 브라우저 내용을 바꿉니다. 저장은 서버가 아니라
localStorage에만 있어서, 기기를 바꾸면 백업 파일로 옮겨 주세요.

## 데이터

`data/worlds.json`

```json
{
  "updatedAt": "2026-12-06T16:47:42+09:00",
  "count": 121,
  "source": "zepeto popular-maps + recently-published-maps ...",
  "sections": ["popular_custom", "recently_published"],
  "failedPages": [],
  "worlds": [
    {
      "mapId": "...", "mapCode": "...", "mapName": "...", "creatorName": "...",
      "summary": "...", "description": "...",
      "like": 94, "likePercent": 94, "hate": 7655,
      "visitors": 19926646, "recentVisitors": 146638,
      "isNew": false, "isRecent": false,
      "mapThumbnail": "https://asset-zepetoful.zepeto.io/...",
      "sourceSection": "popular_custom",
      "url": "https://web.zepeto.me/ko/detail/{mapId}",
      "tags": ["감성·포토"], "keywords": ["포토존", "밤"],
      "publishedAt": "...", "createdAt": "..."
    }
  ]
}
```

- `like`는 제페토가 보여 주는 좋아요 비율(%)입니다. 0이면 아직 평가가 없는 새 월드라 화면에서 `새 월드`로 표시합니다.
- `tags`는 `mapName`·`summary`·`description` 키워드로 붙인 장르 분류(공포·미스터리 / 점프·오비 / 감성·포토 / 일상·롤플레이 / 기타)이고,
  `keywords`는 카드 배지용 세부 키워드(드림코어, 리미널, 포토존, 카페 ...)입니다.
- `isRecent`는 공개된 지 7일 이내라는 뜻이고, 카드의 `NEW` 배지는 `isNew` 또는 `isRecent`일 때 붙습니다.
- recently-published 목록은 한 제작자가 여러 개를 한꺼번에 올리는 경우가 많아,
  같은 제작자 월드를 최대 3개까지만 담습니다(`RECENT_PER_CREATOR`).

## 수집

`crawler/crawl_zepeto.py` — 표준 라이브러리만 사용합니다.

```
python3 crawler/crawl_zepeto.py
```

- 인기: `https://content-fgw.zepeto.io/wapi/map/popular-maps?language=ko&page={0,1,2}&region=KR&mapType=custom`
- 신규: `https://content-fgw.zepeto.io/wapi/map/recently-published-maps?language=ko&page={0,1,2}&region=KR&mapType=custom`
- `mapId`가 같은 월드는 한 번만 담고, 실패한 페이지는 `failedPages`에 남긴 뒤 나머지로 파일을 씁니다.
- 모든 페이지가 실패하면 기존 `data/worlds.json`을 그대로 두고 종료 코드 1로 끝납니다.

## 자동 갱신

`.github/workflows/crawl.yml`

- 매일 UTC 21:00 (KST 06:00)에 실행하고, Actions 탭에서 `Run workflow`로 직접 돌릴 수 있습니다.
- `data/worlds.json`이 바뀌면 `buildit-crawler-bot` 이름으로 자동 커밋·푸시하고, Pages 발행 브랜치(`gh-pages`)에도 같은 데이터를 올립니다.
- 2026-12-06 배포 시점에는 이 파일이 저장소에 아직 없습니다. Pickle의 GitHub 연결에 workflow 쓰기 권한이 없어 푸시가 거부됐습니다(`refusing to allow a GitHub App to create or update workflow`). 저장소 웹에서 `.github/workflows/crawl.yml` 파일을 한 번 추가하면 그대로 동작합니다. 로컬 파일은 `work/buildit-hub/.github/workflows/crawl.yml`에 있습니다.

## 배포

- 저장소: https://github.com/whdhrdus07-beep/buildit-hub
- 라이브: https://whdhrdus07-beep.github.io/buildit-hub/
- Pages 발행 브랜치: `gh-pages` 루트. GitHub Pages API가 권한으로 막혀(`Resource not accessible by integration`) `gh-pages` 브랜치를 올려 자동 활성화했습니다. `main`에서 발행하려면 Settings → Pages에서 Source를 `main` / `(root)`로 바꾸면 됩니다.
