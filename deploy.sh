#!/usr/bin/env bash
# buildit-hub 배포 스크립트
#
# 저장소(whdhrdus07-beep/buildit-hub)가 이미 만들어져 있어야 한다.
# Pickle의 GitHub 연결은 저장소 생성 권한이 없어서, 저장소는 사용자가 한 번 만들어 준다.
#   https://github.com/new?name=buildit-hub&owner=whdhrdus07-beep&visibility=public
#
# 사용: bash deploy.sh
set -euo pipefail

OWNER="whdhrdus07-beep"
REPO="buildit-hub"
SLUG="$OWNER/$REPO"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

echo "== 1/4 저장소 확인"
if ! gh repo view "$SLUG" --json name >/dev/null 2>&1; then
  echo "저장소 $SLUG 가 없습니다."
  echo "아래 링크에서 README 없이 빈 공개 저장소로 만들어 주세요:"
  echo "  https://github.com/new?name=$REPO&owner=$OWNER&visibility=public"
  exit 2
fi
echo "ok: $SLUG"

echo "== 2/4 푸시"
if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/$SLUG.git"
fi
git branch -M main
# 저장소를 README와 함께 만들었다면 그 커밋을 지우지 않고 합쳐서 올린다.
if git ls-remote --exit-code --heads origin >/dev/null 2>&1; then
  git fetch origin
  if git rev-parse --verify --quiet origin/main >/dev/null; then
    git merge --allow-unrelated-histories --no-edit -X ours origin/main >/dev/null 2>&1 || true
  fi
fi
git push -u origin main
echo "ok: main 푸시 완료"

echo "== 3/4 GitHub Pages 활성화 (main 브랜치 / 루트)"
if gh api "repos/$SLUG/pages" >/dev/null 2>&1; then
  echo "이미 Pages가 켜져 있습니다."
else
  gh api --method POST "repos/$SLUG/pages" \
    -f "source[branch]=main" -f "source[path]=/" >/dev/null
  echo "ok: Pages 활성화"
fi

echo "== 4/4 첫 빌드 대기"
for i in $(seq 1 30); do
  STATUS=$(gh api "repos/$SLUG/pages/builds/latest" --jq '.status' 2>/dev/null || echo "pending")
  echo "  [$i] 빌드 상태: $STATUS"
  [ "$STATUS" = "built" ] && break
  sleep 10
done

echo
echo "라이브: https://$OWNER.github.io/$REPO/"
echo "워크플로우: https://github.com/$SLUG/actions"
