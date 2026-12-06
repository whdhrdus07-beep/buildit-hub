#!/usr/bin/env bash
# buildit-hub 데이터 갱신 배포 스크립트
#
# Pages 발행 브랜치가 gh-pages 이기 때문에, 크롤러가 만든 data/worlds.json 을
# gh-pages 에만 올린다. 다른 파일은 건드리지 않는다.
#
# 사용:
#   bash deploy-data.sh              # data/worlds.json 을 gh-pages 에 반영
#   bash deploy-data.sh --crawl      # 크롤러 먼저 실행하고 반영 (예약 작업용)
#   bash deploy-data.sh --dry-run    # 원격에 올리지 않고 단계만 확인
#
# 전제: work/buildit-hub 에 origin(https://github.com/whdhrdus07-beep/buildit-hub.git)이
#       연결돼 있고, gh-pages 브랜치가 원격에 있어야 한다.
set -euo pipefail

OWNER="whdhrdus07-beep"
REPO="buildit-hub"
SLUG="$OWNER/$REPO"
BRANCH="gh-pages"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WT="$ROOT/.git-ghpages"          # 임시 worktree (커밋 후 반드시 지운다)
BOT_NAME="buildit-hub"
BOT_EMAIL="whdhrdus07@users.noreply.github.com"

DO_CRAWL=0
DRY_RUN=0
for arg in "$@"; do
  case "$arg" in
    --crawl) DO_CRAWL=1 ;;
    --dry-run) DRY_RUN=1 ;;
    *) echo "알 수 없는 옵션: $arg"; exit 64 ;;
  esac
done

cd "$ROOT"

cleanup() {
  cd "$ROOT"
  if [ -d "$WT" ]; then
    git worktree remove --force "$WT" >/dev/null 2>&1 || true
  fi
  rm -rf "$WT"
  git worktree prune >/dev/null 2>&1 || true
}
trap cleanup EXIT INT TERM

echo "== 0/5 준비"
if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/$SLUG.git"
fi
echo "ok: origin $(git remote get-url origin)"

if [ "$DO_CRAWL" -eq 1 ]; then
  echo "== 1/5 크롤러 실행"
  python3 crawler/crawl_zepeto.py
else
  echo "== 1/5 크롤러 실행 건너뜀 (--crawl 을 주면 실행)"
fi

echo "== 2/5 데이터 확인"
python3 - "$ROOT/data/worlds.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
assert isinstance(d.get("worlds"), list) and d["worlds"], "worlds 배열이 비었습니다"
print(f"ok: 월드 {len(d['worlds'])}개, 갱신 {d.get('updatedAt')}")
PY

echo "== 3/5 발행 브랜치 받기 ($BRANCH)"
git fetch origin "$BRANCH:refs/remotes/origin/$BRANCH"
if ! git rev-parse --verify --quiet "refs/remotes/origin/$BRANCH" >/dev/null; then
  echo "원격에 $BRANCH 브랜치가 없습니다. 먼저 push 해 주세요."
  exit 2
fi
cleanup
git worktree add --detach "$WT" "refs/remotes/origin/$BRANCH" >/dev/null
echo "ok: worktree $WT ($(git -C "$WT" rev-parse --short HEAD))"

echo "== 4/5 데이터 반영"
cp "$ROOT/data/worlds.json" "$WT/data/worlds.json"
cd "$WT"
git add data/worlds.json
if git diff --cached --quiet; then
  echo "ok: 바뀐 내용 없음, 커밋하지 않습니다."
  exit 0
fi
git -c user.name="$BOT_NAME" -c user.email="$BOT_EMAIL" \
  commit -q -m "data: 제페토 월드 목록 갱신 ($(date '+%Y-%m-%d %H:%M') KST)"
echo "ok: 커밋 $(git rev-parse --short HEAD)"

echo "== 5/5 푸시"
if [ "$DRY_RUN" -eq 1 ]; then
  echo "ok: --dry-run 이라 푸시하지 않았습니다."
else
  git push origin "HEAD:$BRANCH"
  echo "ok: $BRANCH 푸시 완료"

  # Pages 빌드가 끝나 라이브 데이터가 바뀔 때까지 잠깐 기다린다(최대 약 2분). 실패해도 종료 코드는 0.
  EXPECT=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('updatedAt',''))" "$ROOT/data/worlds.json")
  LIVE=""
  for i in $(seq 1 20); do
    LIVE=$(curl -fsS "https://$OWNER.github.io/$REPO/data/worlds.json" 2>/dev/null \
      | python3 -c "import json,sys;print(json.load(sys.stdin).get('updatedAt',''))" 2>/dev/null || true)
    [ "$LIVE" = "$EXPECT" ] && break
    sleep 6
  done
  if [ "$LIVE" = "$EXPECT" ]; then
    echo "ok: 라이브 반영 확인 ($LIVE)"
  else
    echo "참고: 라이브 확인은 아직입니다(푸시는 완료). 1~2분 뒤 다시 보면 반영됩니다."
  fi
fi

cd "$ROOT"
echo "라이브: https://$OWNER.github.io/$REPO/"
