#!/usr/bin/env bash
# Publish the generated files while preserving older report commits.
set -euo pipefail

git fetch --no-tags origin "refs/heads/${SOURCE_BRANCH}"
if [[ $(git rev-parse FETCH_HEAD) != "$SOURCE_SHA" ]]; then
  echo "Основная ветка уже обновилась. Отчёт этого коммита доступен в артефакте запуска." >> "$GITHUB_STEP_SUMMARY"
  exit 0
fi

tree="$RUNNER_TEMP/room-window-publication"
git ls-remote --heads origin refs/heads/reports > "$RUNNER_TEMP/room-window-reports-ref"
if [[ -s "$RUNNER_TEMP/room-window-reports-ref" ]]; then
  git fetch --no-tags origin refs/heads/reports
  git worktree add --detach "$tree" FETCH_HEAD
else
  git worktree add --orphan -b reports "$tree"
fi
cp build/{report.html,windows.json,SUBMISSION.md} "$tree/"
git -C "$tree" add -- SUBMISSION.md report.html windows.json
git -C "$tree" -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
  commit -m "Отчёт для ${SOURCE_SHA} (запуск ${GITHUB_RUN_ID}, попытка ${GITHUB_RUN_ATTEMPT})"
git -C "$tree" push origin HEAD:refs/heads/reports
report_sha=$(git -C "$tree" rev-parse HEAD)
echo "[Таблица и журналы для этой версии](${REPO_URL}/blob/${report_sha}/SUBMISSION.md)" >> "$GITHUB_STEP_SUMMARY"
