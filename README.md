# Buildit Hub · 제페토 크리에이터 작업실

제페토 빌드잇(Build it) 크리에이터를 위한 개인 작업실 웹앱입니다.
인기·신규 크리에이터 월드를 매일 자동으로 모아 감성 레퍼런스로 보여 주고,
맵 아이디어 보드와 맵별 수정 체크리스트를 이 브라우저에 저장합니다.

- 라이브: https://whdhrdus07-beep.github.io/buildit-hub/
- 만든 날: 2026-12-06

## 화면

| 탭 | 하는 일 |
| --- | --- |
| 🌫️ 오늘의 감성 월드 | `data/worlds.json`을 읽어 카드로 보여 줍니다. 장르 필터(전체 / ★ 저장됨 / 감성·포토 / 공포·미스터리 / 일상·롤플레이 / 점프·오비 / 🗺️ 관광 / 미분류)와 월드명·제작자·키워드 검색, 카드별 ★ 저장과 레퍼런스 메모, 카드별 `숨김`(🙈)과 상단 `숨김 목록 (N)`에서 복원·전체 복원. 고른 테마 안에서 제작 도구 필터(`전체` / `🧱 빌드잇 월드` / `🎮 유니티 월드`)로 한 번 더 거르고, 카드 왼쪽 위 배지로 `관광`·`🎮 유니티`/`🧱 빌드잇`을 한눈에 구분합니다. 월드는 태그를 딱 하나만 갖고, 카드의 `태그`·`도구` 상자에서 다른 태그·제작 도구로 옮기거나 `태그 빼기 · 미분류`로 뺄 수 있습니다(↺로 원래 값 복귀). ★로 저장한 월드는 `전체`·카테고리 목록에서 빠지고 `★ 저장됨`에만 보이며, ★를 다시 누르면 원래 자리로 돌아옵니다. 처음에는 24개만 그리고 `더 보기 (남은 N개)`로 이어 붙입니다. |
| 🗺️ 맵 아이디어 보드 | 왼쪽에 메모·태그를 적는 입력 칸, 오른쪽에 아이디어 → 구상중 → 제작중 → 완성 네 칸 보드(좁은 화면은 위아래로 쌓이고 보드는 옆으로 넘김). 태그는 장르·제작 도구·분위기·기믹·요소로 묶인 선택 상자에서 눌러 붙이고, 직접 입력도 됩니다. 보드 상단 태그 필터로 같은 태그만 걸러 봅니다. |
| 🛠️ 맵 수정 메모 | 맵 이름·우선순위(급함/보통/나중)·내용으로 체크리스트 추가. 완료 체크, 삭제, 미완료/전체 필터. |

헤더의 `백업 내보내기`는 저장·태그 변경(`categoryOverrides`)·메모·아이디어·수정 메모·숨김 목록을 JSON 한 파일로 내려받고,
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
      "visitors": 18084265, "visitCount": 18084265, "recentVisitors": 146638,
      "isNew": false, "isRecent": false,
      "mapThumbnail": "https://asset-zepetoful.zepeto.io/...",
      "screenshots": ["https://asset-zepetoful.zepeto.io/.../screenshot_1/w642", "..."],
      "sourceSection": "popular_custom",
      "zepetoMapType": "new_world",
      "buildType": "유니티",
      "url": "https://web.zepeto.me/ko/detail/{mapId}",
      "playUrl": "zepeto://home/menu/world?custom={mapCode}",
      "tags": ["감성·포토"], "keywords": ["포토존", "밤"],
      "publishedAt": "...", "createdAt": "..."
    }
  ]
}
```

- `like`는 제페토가 보여 주는 좋아요 비율(%)입니다. 0이면 아직 평가가 없는 새 월드라 화면에서 `새 월드`로 표시합니다.
- `visitors`(=`visitCount`)는 **누적(전체) 방문수**, `recentVisitors`는 최근 방문수입니다. 카드에는 누적을 `방문 78만`처럼 줄여 쓰고, 정확한 숫자와 최근 방문은 마우스를 올리면(title) 보입니다.
- `screenshots`는 카드 호버 슬라이드용 스크린샷(API `mapScreenshot` = w642, 최대 4장)입니다. 2장 이상이면 1초마다 넘어가고, 1장 이하이면 대표 이미지만 씁니다.
- `playUrl`은 제페토 앱 바로 플레이 딥링크입니다. ZEPETO 웹 상세 페이지의 `플레이` 버튼이 모바일에서 쓰는 것과 같은 스킴(`zepeto://home/menu/world?{mapType}={mapCode}`)이고, 웹에는 별도 https 플레이 주소가 없습니다(PC에서는 웹 로그인 뒤 `zepeto://world/quickenter?...&token=`로 넘어갑니다).
- `tags`는 `mapName`·`summary`·`description` 키워드로 붙인 장르 분류(공포·미스터리 / 점프·오비 / 관광 / 감성·포토 / 일상·롤플레이)이고,
  **월드당 하나만** 붙습니다(같은 맵이 여러 태그에 겹치지 않게). 키워드가 하나도 안 걸리면 `감성·포토`로 둡니다.
  `keywords`는 카드 배지용 세부 키워드(드림코어, 리미널, 포토존, 카페 ...)입니다.
- `zepetoMapType`은 제페토 월드 API의 mapType 원본, `buildType`은 제작 도구 구분입니다.
  `new_world`(월드 ID가 역도메인 `com.xxx.yyy`, `minVersion` 있음, `zepeto://gamesystem/...` 딥링크)는 **유니티** 월드,
  `custom`(8자리 월드 코드 예 `49522AAD`)은 **빌드잇** 월드, 그 밖은 `미확인`으로 둡니다. 카드에서 직접 바꾼 값은 브라우저(`buildOverrides`)에만 저장합니다.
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

`crawler/normalize_single_tag.py` — 이미 저장된 데이터의 태그를 크롤러와 같은 규칙으로 다시 매겨 월드당 1개로 맞추고, `buildType`(유니티/빌드잇/미확인)이 없는 예전 데이터에는 채워 넣습니다.

```
python3 crawler/normalize_single_tag.py
```

## 자동 갱신

지금은 Pickle 예약 작업이 매일 한 번 크롤러를 돌려 `data/worlds.json`을 `gh-pages` 브랜치에 푸시합니다.
수집이 끝나면 화면 아래 안내줄의 갱신 시각이 바뀝니다.

```
python3 crawler/crawl_zepeto.py      # 1) 월드 수집
bash deploy-data.sh --crawl          # 2) 수집 + gh-pages 푸시를 한 번에 (--dry-run 으로 확인)
```

GitHub Actions는 지금 돌지 않습니다. `.github/workflows/crawl.yml` 파일이 Pickle의 GitHub 연결에
workflow 쓰기 권한이 없어 원격에 올라가지 않았기 때문입니다(`refusing to allow a GitHub App to
create or update workflow`). 나중에 Actions로 옮기고 싶으면 저장소 웹에서 Add file → Create new file 로
`.github/workflows/crawl.yml` 을 만들어 아래 로컬 파일 내용을 붙여 넣으면 됩니다.
파일 경로: `work/buildit-hub/.github/workflows/crawl.yml` (매일 UTC 21:00 = KST 06:00 실행, gh-pages 동시 갱신 포함).

## 배포

- 저장소: https://github.com/whdhrdus07-beep/buildit-hub
- 라이브: https://whdhrdus07-beep.github.io/buildit-hub/ (HTTP 200)
- Pages 소스: `gh-pages` 브랜치의 `/` 루트입니다. `main`이 아닙니다.
- GitHub Pages API가 권한으로 막혀(`Resource not accessible by integration`) `gh-pages` 브랜치를 올려
  Pages를 자동 활성화했습니다. 그 뒤로는 `gh-pages`에 푸시할 때마다 사이트가 다시 빌드됩니다.
- 앱 코드는 `main`에, 데이터 갱신은 `gh-pages`에 올라갑니다. 앱 코드를 고치면 화면에 반영되도록
  `gh-pages`에도 함께 올려야 합니다(`deploy.sh` 는 main 푸시와 Pages 활성화를 담당, `deploy-data.sh` 는 데이터만 gh-pages에 푸시).
- `index.html`만 고쳤을 때는 `gh-pages` worktree에 `index.html`만 복사해 커밋·푸시합니다. `data/worlds.json`은 건드리지 않습니다(크롤러가 올린 최신본 보존).
- `main`의 `data/worlds.json` 은 배포 시점 스냅샷이고, 화면이 실제로 읽는 데이터는 `gh-pages` 의 것입니다.
- 갱신 시각은 화면 아래 안내줄에 표시됩니다.
