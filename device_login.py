#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GitHub 设备码登录：不用手撸 PAT，手机上输个 8 位码点一下就行。

  python3 device_login.py start   # 申请设备码，打印 user_code
  python3 device_login.py wait    # 轮询到拿到 token，写入 .token
"""
import http.client, json, os, sys, time, urllib.parse

CLIENT_ID = "178c6fc778ccc68e1d6a"  # GitHub CLI 官方公开 OAuth App
SCOPE = "repo"
HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.join(HERE, ".device.json")
TOK = os.path.join(HERE, ".token")


def post(path, fields, host="github.com", accept="application/json", tries=4):
    body = urllib.parse.urlencode(fields)
    last = None
    for k in range(tries):
        try:
            conn = http.client.HTTPSConnection(host, timeout=45)
            conn.request("POST", path, body=body, headers={
                "Accept": accept,
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "apk-publish",
            })
            r = conn.getresponse()
            raw = r.read().decode("utf-8", "replace")
            conn.close()
            return r.status, raw
        except (OSError, TimeoutError) as e:  # 手机网络易抖，重试
            last = e
            time.sleep(1 + k * 2)
    raise last


def start():
    st, raw = post("/login/device/code", {"client_id": CLIENT_ID, "scope": SCOPE})
    js = json.loads(raw)
    if "user_code" not in js:
        print("申请失败:", st, raw[:300]); sys.exit(1)
    json.dump(js, open(DEV, "w"))
    print("打开这个网址:", js["verification_uri"])
    print("输入这个码  :", js["user_code"])
    print("有效期      :", js["expires_in"], "秒")


def wait():
    js = json.load(open(DEV))
    dev, interval = js["device_code"], js.get("interval", 5)
    deadline = time.time() + js.get("expires_in", 900) - 10
    while time.time() < deadline:
        st, raw = post("/login/oauth/access_token", {
            "client_id": CLIENT_ID,
            "device_code": dev,
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        })
        try:
            r = json.loads(raw)
        except Exception:
            r = {}
        if r.get("access_token"):
            open(TOK, "w").write(r["access_token"])
            os.chmod(TOK, 0o600)
            print("OK 已拿到 token，写入 .token")
            return
        err = r.get("error", "?")
        if err not in ("authorization_pending", "slow_down"):
            print("失败:", err, r.get("error_description", "")); sys.exit(2)
        time.sleep(interval if err != "slow_down" else interval + 2)
    print("超时：码过期了，重新跑 start"); sys.exit(3)


if __name__ == "__main__":
    {"start": start, "wait": wait}[sys.argv[1]]()
