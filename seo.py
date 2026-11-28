#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""统一维护「主站 + 国内镜像」的 SEO 元信息，避免手改多处导致 canonical 不一致。

为什么要这个脚本：站点会同时部署在 GitHub Pages（海外可达，百度蜘蛛拿不到）
和国内镜像（爬虫可达）两个地址上。两边内容完全一样，如果各自写自己的 canonical，
就等于让搜索引擎在两条同内容 URL 之间二选一，权重被拆散。约定是：

    只保留 **一个** 权威地址（canonical），所有部署、sitemap、robots 都指向它。

用法：
    python seo.py                       # 查看当前权威地址与三处是否一致
    python seo.py --base https://x/     # 切换权威地址（改 canonical / og:url / sitemap / robots）
    python seo.py --check               # 只检查，不一致返回码 1（可放进 CI）

只改这四个地方，其它内容不动：
    1. index.html  <link rel="canonical">
    2. index.html  og:url / og:image / twitter:image
    3. sitemap.xml <loc> 与 <lastmod>
    4. robots.txt  末尾的 Sitemap 行
"""

from __future__ import annotations

import argparse
import datetime
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(ROOT, "index.html")
SITEMAP = os.path.join(ROOT, "sitemap.xml")
ROBOTS = os.path.join(ROOT, "robots.txt")

DEFAULT_BASE = "https://neurotracee.github.io/pdf-site/"


def read(path):
    return io.open(path, encoding="utf-8").read()


def write(path, text):
    io.open(path, "w", encoding="utf-8", newline="\n").write(text)


def norm(base: str) -> str:
    """权威地址统一成 `https://host/path/` 形式：带协议、以 / 结尾。"""
    base = base.strip()
    if not base.startswith(("http://", "https://")):
        base = "https://" + base
    if not base.endswith("/"):
        base += "/"
    return base


def current_base(html: str) -> str:
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    return norm(m.group(1)) if m else DEFAULT_BASE


def apply_base(base: str, today: str) -> list[str]:
    base = norm(base)
    changed = []

    html = read(INDEX)
    new = re.sub(r'(<link rel="canonical" href=")[^"]+(")',
                 lambda m: m.group(1) + base + m.group(2), html)
    new = re.sub(r'(<meta property="og:url" content=")[^"]+(")',
                 lambda m: m.group(1) + base + m.group(2), new)
    for prop in ("og:image", "twitter:image"):
        new = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]+(")' % prop,
                     lambda m: m.group(1) + base + "og-cover.png" + m.group(2), new)
    if new != html:
        write(INDEX, new)
        changed.append("index.html")

    sm = read(SITEMAP)
    new = re.sub(r"<loc>[^<]+</loc>", "<loc>%s</loc>" % base, sm)
    new = re.sub(r"<lastmod>[^<]+</lastmod>", "<lastmod>%s</lastmod>" % today, new)
    if new != sm:
        write(SITEMAP, new)
        changed.append("sitemap.xml")

    rb = read(ROBOTS)
    new = re.sub(r"(?m)^Sitemap: .*$", "Sitemap: %ssitemap.xml" % base, rb)
    if new != rb:
        write(ROBOTS, new)
        changed.append("robots.txt")

    return changed


def check() -> int:
    html = read(INDEX)
    base = current_base(html)
    problems = []

    for prop in ("og:url",):
        m = re.search(r'<meta property="%s" content="([^"]+)"' % prop, html)
        if not m or norm(m.group(1)) != base:
            problems.append("index.html %s 与 canonical 不一致" % prop)
    for prop in ("og:image", "twitter:image"):
        m = re.search(r'<meta (?:property|name)="%s" content="([^"]+)"' % prop, html)
        if not m or not norm(m.group(1)).startswith(base):
            problems.append("index.html %s 不在权威地址下" % prop)

    m = re.search(r"<loc>([^<]+)</loc>", read(SITEMAP))
    if not m or norm(m.group(1)) != base:
        problems.append("sitemap.xml 的 <loc> 与 canonical 不一致")

    m = re.search(r"(?m)^Sitemap: (\S+)$", read(ROBOTS))
    if not m or norm(m.group(1)) != norm(base + "sitemap.xml"):
        problems.append("robots.txt 的 Sitemap 与实际不一致")

    print("权威地址（canonical）：%s" % base)
    if problems:
        for p in problems:
            print("  ✗ " + p)
        print("修法：python seo.py --base %s" % base)
        return 1
    print("  ✓ index.html / sitemap.xml / robots.txt 三处一致")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="统一站点 canonical / sitemap / robots")
    ap.add_argument("--base", help="新的权威地址，例如 https://pdf.example.com/")
    ap.add_argument("--check", action="store_true", help="只检查一致性")
    args = ap.parse_args()

    if args.base:
        today = datetime.date.today().isoformat()
        changed = apply_base(args.base, today)
        print("权威地址已切换为 %s" % norm(args.base))
        print("改动：%s" % ("、".join(changed) if changed else "无（本来就是它）"))
        return 0

    return check()


if __name__ == "__main__":
    sys.exit(main())
