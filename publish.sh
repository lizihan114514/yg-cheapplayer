#!/bin/bash
# 一键发布：建仓库 -> 推 README -> 建 Release -> 上传 APK
# 前提：/root/workspace/apk-publish/.token 里放了有 repo 权限的 PAT
set -euo pipefail
cd "$(dirname "$0")"

OWNER="lizihan114514"
REPO="yg-cheapplayer"
SLUG="$OWNER/$REPO"
TAG="v1.14.514-0721.67"
NAME="用便宜模型的播放器 v1.14.514"
APK="$(ls /root/.dsh/attachments/v1/files/22/*/*.apk | head -1)"

[ -s .token ] || { echo "缺少 .token：先 echo -n ghp_xxx > .token"; exit 1; }
TOKEN="$(tr -d '\r\n' < .token)"
export GITHUB_TOKEN="$TOKEN"

echo "== 1/3 建仓库 =="
python3 - "$SLUG" "$TOKEN" <<'PY'
import http.client, json, sys, urllib.parse
slug, token = sys.argv[1], sys.argv[2]
def call(method, path, body=None):
    c = http.client.HTTPSConnection("api.github.com", timeout=60)
    h = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
         "User-Agent": "apk-publish", "X-GitHub-Api-Version": "2022-11-28"}
    data = json.dumps(body).encode() if body else None
    if data: h["Content-Type"] = "application/json"
    c.request(method, path, body=data, headers=h)
    r = c.getresponse(); raw = r.read(); c.close()
    return r.status, (json.loads(raw) if raw else {})
st, js = call("GET", f"/repos/{slug}")
if st == 200:
    print("仓库已存在:", js["html_url"])
else:
    st, js = call("POST", "/user/repos", {"name": slug.split("/")[1], "private": False,
        "description": "用便宜模型的播放器 · Android 东方同人播放器 APK 发布", "auto_init": False})
    print("已创建:", js.get("html_url") or js)
PY

echo "== 2/3 推送仓库内容 =="
git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "https://x-access-token:${TOKEN}@github.com/${SLUG}.git"
git push -u origin main

echo "== 3/3 建 Release 并上传 APK =="
python3 upload_release.py --repo "$SLUG" --apk "$APK" --tag "$TAG" \
  --name "$NAME" --notes-file README.md --label "Android APK"
