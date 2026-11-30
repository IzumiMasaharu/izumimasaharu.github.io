"""
从各个平台抓取最新头像，保存到 src/avatars/<key>.webp。

由 .github/workflows/update-avatars.yml 每天自动运行一次；也可以本地手动跑：
    pip install pillow
    python tools/update-avatars.py

规则：
  - 只有头像地址变了才重新下载，地址没变就跳过。
  - 地址变了也先按像素和旧图比较，画面基本一致就不改文件（避免每天都产生提交）。
  - 某个平台抓取失败时保留原来的图片，不影响其他平台。
  - 抓取记录写在 src/avatars/avatars.json。

新增平台：在 SOURCES 里加一项，key 要和页面里 src/avatars/<key>.webp 的文件名一致。
"""
import io
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta

from PIL import Image, ImageChops, ImageStat

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "src", "avatars")
MANIFEST = os.path.join(OUT_DIR, "avatars.json")
SIZE = 200
DIFF_THRESHOLD = 8  # 各通道平均像素差（0-255），低于此值视为同一张头像
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def get(url, headers=None, timeout=20):
    h = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"}
    h.update(headers or {})
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_json(url, headers=None):
    return json.loads(get(url, headers).decode("utf-8"))


def get_text(url, headers=None):
    return get(url, headers).decode("utf-8", "replace")


def og_image(url, headers=None):
    m = re.search(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', get_text(url, headers))
    if not m:
        raise ValueError("页面里没找到 og:image")
    return m.group(1).replace("&amp;", "&")


# ---------- 各平台 ----------
# 每个函数返回 (头像图片地址, 下载图片时需要的额外请求头)

def github():
    return get_json("https://api.github.com/users/IzumiMasaharu")["avatar_url"], None


def bilibili():
    d = get_json("https://api.bilibili.com/x/web-interface/card?mid=350892754",
                 {"Referer": "https://space.bilibili.com/"})
    if d.get("code") != 0:
        raise ValueError(f"B站接口返回 {d.get('code')} {d.get('message')}")
    return d["data"]["card"]["face"], {"Referer": "https://www.bilibili.com/"}


def telegram():
    return og_image("https://t.me/imoutomoe"), None


def pixiv():
    d = get_json("https://www.pixiv.net/ajax/user/43651846", {"Referer": "https://www.pixiv.net/"})
    return d["body"]["imageBig"], {"Referer": "https://www.pixiv.net/"}


def zhihu():
    d = get_json("https://www.zhihu.com/api/v4/members/techotaku-12")
    return d["avatar_url"].replace("_xl.", "_xll."), None


def niconico():
    return og_image("https://www.nicovideo.jp/user/130799092"), None


def csdn():
    html = get_text("https://blog.csdn.net/imoutonomoe")
    m = re.search(r'(https?:)?//profile-avatar\.csdnimg\.cn/[^"\'\s!]+', html)
    if not m:
        raise ValueError("页面里没找到头像")
    url = m.group(0)
    return ("https:" + url if url.startswith("//") else url), None


def qq():
    return "https://q1.qlogo.cn/g?b=qq&nk=1409975342&s=640", None


def youtube():
    return og_image("https://www.youtube.com/@dogofyoimiya"), None


def x():
    # X 没有免登录接口，借用 unavatar.io 的免费服务
    return get_json("https://unavatar.io/x/masaharu_izumi?json")["url"], None


def steam():
    xml = get_text("https://steamcommunity.com/profiles/76561199044927524/?xml=1")
    m = re.search(r"<avatarFull><!\[CDATA\[(.+?)\]\]></avatarFull>", xml)
    if not m:
        raise ValueError("没找到 avatarFull")
    return m.group(1), None


def myanimelist():
    d = get_json("https://api.jikan.moe/v4/users/RikkiLove")["data"]["images"]
    return (d.get("webp") or d["jpg"])["image_url"], None


def miyoushe():
    d = get_json("https://bbs-api.miyoushe.com/user/wapi/getUserFullInfo?gids=2&uid=74922506",
                 {"Referer": "https://www.miyoushe.com/", "Origin": "https://www.miyoushe.com"})
    if d.get("retcode") != 0:
        raise ValueError(f"米游社接口返回 {d.get('retcode')} {d.get('message')}")
    return d["data"]["user_info"]["avatar_url"], None


def reddit():
    d = get_json("https://www.reddit.com/user/No-Pay-9845/about.json")["data"]
    url = d.get("snoovatar_img") or d["icon_img"]
    return url.split("?")[0], None


# key -> 抓取函数。key 就是 src/avatars/<key>.webp 的文件名
SOURCES = {
    "github": github,
    "bilibili": bilibili,
    "telegram": telegram,
    "pixiv": pixiv,
    "zhihu": zhihu,
    "niconico": niconico,
    "csdn": csdn,
    "qq": qq,
    "youtube": youtube,
    "x": x,
    "steam": steam,
    "myanimelist": myanimelist,
    # 下面两个经常拦截服务器 IP，失败了就保留原图
    "miyoushe": miyoushe,
    "reddit": reddit,
}


def same_image(a, path):
    # 按像素比较，CDN 重新压缩或 Pillow 版本不同造成的细微差异视为没变
    try:
        b = Image.open(path).convert("RGBA")
    except Exception:
        return False
    if b.size != a.size:
        return False
    diff = ImageStat.Stat(ImageChops.difference(a, b)).mean
    return max(diff) < DIFF_THRESHOLD


def save_avatar(data, path):
    im = Image.open(io.BytesIO(data))
    im.seek(0)
    im = im.convert("RGBA")
    # 居中裁成正方形再缩小
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    im = im.resize((SIZE, SIZE), Image.LANCZOS)
    if os.path.exists(path) and same_image(im, path):
        return False
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=86, method=6)
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    return True


def main():
    only = set(sys.argv[1:])
    os.makedirs(OUT_DIR, exist_ok=True)
    manifest = {}
    if os.path.exists(MANIFEST):
        with open(MANIFEST, encoding="utf-8") as f:
            manifest = json.load(f)

    today = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
    rows = []
    for key, fn in SOURCES.items():
        if only and key not in only:
            continue
        path = os.path.join(OUT_DIR, key + ".webp")
        entry = manifest.get(key, {})
        try:
            url, headers = fn()
            if url == entry.get("source") and os.path.exists(path):
                status = "没变"
            else:
                changed = save_avatar(get(url, headers), path)
                entry["source"] = url
                if changed:
                    entry["updated"] = today
                status = "已更新" if changed else "没变"
            entry["checked"] = today
            entry.pop("error", None)
        except Exception as e:  # 单个平台失败不影响其他平台
            status = "失败，保留旧图"
            entry["error"] = f"{type(e).__name__}: {e}"[:200]
        manifest[key] = entry
        rows.append((key, status, entry.get("error", "")))
        time.sleep(0.5)

    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")

    lines = ["| 平台 | 结果 | 说明 |", "| --- | --- | --- |"]
    lines += [f"| {k} | {s} | {e} |" for k, s, e in rows]
    report = "\n".join(lines)
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("## 头像更新结果\n\n" + report + "\n")


if __name__ == "__main__":
    main()
