#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 APK 发布到 GitHub：建仓库 -> 建 Release -> 上传资产（流式，支持 >100MB）。

用法：
  export GITHUB_TOKEN=ghp_xxx
  python3 upload_release.py --repo OWNER/REPO --apk "/path/app.apk" \
      --tag v1.14.514-0721.67 --name "便宜模型做的播放器 v1.14.514" \
      --notes-file README.md --private

只用标准库，无需 curl / gh。
"""
import argparse, json, http.client, mimetypes, os, sys, time, urllib.parse

API = "https://api.github.com"
UP = "uploads.github.com"
UA = "apk-publish/1.0"


def req(method, url, token, data=None, ctype="application/json", timeout=60, ok=(200, 201, 204)):
    parts = urllib.parse.urlsplit(url if url.startswith("http") else API + url)
    conn = http.client.HTTPSConnection(parts.netloc, timeout=timeout)
    path = parts.path + ("?" + parts.query if parts.query else "")
    body = json.dumps(data).encode() if isinstance(data, (dict, list)) else (data or b"")
    hdr = {
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": UA,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if body:
        hdr["Content-Type"] = ctype
    conn.request(method, path, body=body or None, headers=hdr)
    r = conn.getresponse()
    raw = r.read()
    conn.close()
    try:
        js = json.loads(raw) if raw else {}
    except Exception:
        js = {"raw": raw.decode("utf-8", "replace")}
    if r.status not in ok:
        raise SystemExit(f"[{method} {parts.path}] {r.status} {js.get('message', raw[:300])}")
    return js, r.status


def ensure_repo(token, slug, private, desc):
    owner, name = slug.split("/", 1)
    js, _ = req("GET", f"/repos/{slug}", token, ok=(200, 404))
    if js.get("full_name"):
        print(f"仓库已存在: {js['html_url']}")
        return js
    me, _ = req("GET", "/user", token)
    if me["login"].lower() != owner.lower():
        js, _ = req("GET", f"/orgs/{owner}", token)  # 组织归属需要 org 权限
    js, _ = req("POST", "/user/repos", token, {
        "name": name, "private": private, "description": desc,
        "has_issues": True, "has_wiki": False, "auto_init": False,
    })
    print(f"已创建仓库: {js['html_url']}")
    return js


def ensure_release(token, slug, tag, name, notes, prerelease):
    js, _ = req("GET", f"/repos/{slug}/releases/tags/{tag}", token, ok=(200, 404))
    if js.get("id"):
        print(f"Release 已存在: {js['html_url']}")
        return js
    js, _ = req("POST", f"/repos/{slug}/releases", token, {
        "tag_name": tag, "name": name, "body": notes,
        "draft": False, "prerelease": prerelease,
    })
    print(f"已创建 Release: {js['html_url']}")
    return js


def upload_asset(token, release, apk, label):
    upload_url = release["upload_url"].split("{")[0]
    fname = os.path.basename(apk)
    for a in release.get("assets", []):
        if a["name"] == fname:
            req("DELETE", f"/repos/{release['url'].split('/repos/')[1]}/releases/assets/{a['id']}", token)
            print("已删除同名旧资产")
    size = os.path.getsize(apk)
    q = urllib.parse.urlencode({"name": fname, "label": label})
    parts = urllib.parse.urlsplit(upload_url)
    conn = http.client.HTTPSConnection(UP, timeout=1800)
    conn.putrequest("POST", f"{parts.path}?{q}")
    conn.putheader("Authorization", "Bearer " + token)
    conn.putheader("Accept", "application/vnd.github+json")
    conn.putheader("User-Agent", UA)
    conn.putheader("Content-Type", "application/vnd.android.package-archive")
    conn.putheader("Content-Length", str(size))
    conn.endheaders()
    sent = 0
    t0 = time.time()
    with open(apk, "rb") as f:
        while True:
            chunk = f.read(4 << 20)
            if not chunk:
                break
            conn.send(chunk)
            sent += len(chunk)
            pct = sent * 100 // size
            sys.stderr.write(f"\r上传 {sent/1048576:7.1f}/{size/1048576:.1f} MB  {pct:3d}%")
            sys.stderr.flush()
    r = conn.getresponse()
    raw = r.read()
    conn.close()
    sys.stderr.write("\n")
    if r.status >= 400:
        raise SystemExit(f"上传失败 {r.status}: {raw[:400].decode('utf-8', 'replace')}")
    return json.loads(raw), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="OWNER/REPO")
    ap.add_argument("--apk", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--name", default=None)
    ap.add_argument("--notes-file", default=None)
    ap.add_argument("--label", default="Android APK")
    ap.add_argument("--private", action="store_true")
    ap.add_argument("--prerelease", action="store_true")
    ap.add_argument("--desc", default="Android 播放器")
    a = ap.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("缺少 GITHUB_TOKEN 环境变量（需要 repo 权限的 PAT）")
    if not os.path.isfile(a.apk):
        raise SystemExit(f"APK 不存在: {a.apk}")

    notes = open(a.notes_file, encoding="utf-8").read() if a.notes_file else ""
    ensure_repo(token, a.repo, a.private, a.desc)
    rel = ensure_release(token, a.repo, a.tag, a.name or a.tag, notes, a.prerelease)
    asset, secs = upload_asset(token, rel, a.apk, a.label)
    print(f"完成，用时 {secs:.0f}s")
    print("下载地址:", asset["browser_download_url"])
    print("Release:", rel["html_url"])


if __name__ == "__main__":
    main()
