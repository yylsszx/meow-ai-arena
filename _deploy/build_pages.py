#!/usr/bin/env python3
"""Build a browsable static mirror of the meow-ai-arena repository for Cloudflare Pages.

Reproduces the deployed site exactly:
  - every repository file is copied verbatim
  - a directory index.html is generated for every directory that has none
  - the root index.html is the custom hand-written homepage
  - the build source directory (_deploy/) and .git are excluded
"""
import os, sys, shutil, urllib.parse, argparse

BASE_DIR = "_deploy"          # build source directory, excluded from output
MIRROR_DATE = "2026-12-16"    # date shown in directory listings
UPSTREAM_HASH = "804b8d8"     # upstream HEAD short hash shown in footer

DIR_HTML = '''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>📂 /{rel} · meow-ai-arena</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='11' cy='12' r='3.5' fill='%23ffbe5a'/%3E%3Ccircle cx='21' cy='12' r='3.5' fill='%23ffbe5a'/%3E%3Cellipse cx='16' cy='21' rx='6.5' ry='5' fill='%23ffbe5a'/%3E%3C/svg%3E">
<style>
:root{{--bg:#0c0f16;--bg2:#10141d;--card:#151a26;--line:rgba(255,190,90,.14);
--txt:#e8e2d5;--dim:#9aa0ad;--amber:#ffbe5a;--amber2:#ffd28f}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:var(--bg);color:var(--txt);font-family:system-ui,-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif;line-height:1.7;-webkit-font-smoothing:antialiased}}
a{{color:var(--amber);text-decoration:none}}a:hover{{text-decoration:underline}}
.wrap{{max-width:1060px;margin:0 auto;padding:0 22px}}
header.site{{border-bottom:1px solid var(--line);background:var(--bg2)}}
header.site .bar{{display:flex;align-items:center;gap:10px;padding:12px 0;font-size:14px;color:var(--dim)}}
header.site .bar a{{color:var(--amber)}}
.crumb{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:14px 0;color:var(--dim);font-size:14px}}
.crumb a{{color:var(--amber)}} .crumb .sep{{opacity:.4}}
h1{{font-size:22px;margin:8px 0 4px;color:var(--amber2);word-break:break-all}}
main{{padding:26px 0 60px}}
table{{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:14px}}
th,td{{padding:10px 14px;text-align:left;border-bottom:1px solid rgba(255,190,90,.08)}}
th{{color:var(--amber);font-weight:600;font-size:13px;background:rgba(255,190,90,.06)}}
td.dim{{color:var(--dim);font-size:13px;white-space:nowrap}}
tr:last-child td{{border-bottom:none}}
.up{{display:inline-block;margin-bottom:14px;font-size:14px;color:var(--dim)}}
footer{{border-top:1px solid var(--line);padding:22px 0;color:var(--dim);font-size:13px;background:var(--bg2);text-align:center}}
.count{{color:var(--dim);font-size:13px;margin:6px 0 16px}}
.ic{{margin-right:8px}}
</style></head>
<body><header class="site"><div class="wrap"><div class="crumb">{crumb}</div></div></header>
<main><div class="wrap">
<h1>📂 /{rel}</h1>
<p class="count">{nd} 个子目录 · {nf} 个文件</p>
<table><thead><tr><th style="width:62%">名称</th><th>大小</th><th>修改日期</th></tr></thead>
<tbody><tr><td><a href="{parent}">⬆ ..（上级目录）</a></td><td class="dim"></td><td class="dim"></td></tr>{rows}</tbody></table>
</div></main>
<footer>meow-ai-arena 静态镜像 · 由目录索引生成 · 内容来自上游仓库 @ {hash} · 部署于 Cloudflare Pages</footer></body></html>'''


def human_size(n):
    if n < 1024:
        return f"{n:,} B"
    if n < 1024 * 1024:
        return f"{n/1024:.1f} KB"
    return f"{n/(1024*1024):.1f} MB"


def q(name):
    return urllib.parse.quote(name)


def make_crumb(parts):
    s = '<a href="/">🏠 meow-ai-arena 镜像</a>'
    for i, p in enumerate(parts):
        s += '<span class="sep">/</span>'
        if i < len(parts) - 1:
            href = "/" + "/".join(q(x) for x in parts[:i+1]) + "/"
            s += f'<a href="{href}">{p}</a>'
        else:
            s += f'<strong>{p}</strong>'
    return s


def gen_index(parts, entries, repo):
    rel = "/".join(parts)
    dirs = sorted([e for e in entries if e[0]], key=lambda e: e[1].lower())
    files = sorted([e for e in entries if not e[0]], key=lambda e: e[1].lower())
    parent = "/" + "/".join(q(x) for x in parts[:-1]) + "/" if len(parts) > 1 else "/"
    rows = ""
    for isdir, name in dirs:
        rows += (f'<tr><td><span class="ic">📁</span><a href="{q(name)}/">{name}/</a></td>'
                 f'<td class="dim">—</td><td class="dim">{MIRROR_DATE}</td></tr>')
    for isdir, name in files:
        fp = os.path.join(repo, *parts, name)
        rows += (f'<tr><td><span class="ic">📄</span><a href="{q(name)}">{name}</a></td>'
                 f'<td class="dim">{human_size(os.path.getsize(fp))}</td><td class="dim">{MIRROR_DATE}</td></tr>')
    return DIR_HTML.format(rel=rel, crumb=make_crumb(parts), nd=len(dirs), nf=len(files),
                           parent=parent, rows=rows, hash=UPSTREAM_HASH)


def build(repo, out, homepage):
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    for root, dnames, fnames in os.walk(repo):
        rel = os.path.relpath(root, repo)
        parts = [] if rel == "." else rel.split(os.sep)
        dnames[:] = [d for d in dnames if d != ".git" and d != BASE_DIR]
        fnames = [f for f in fnames if f not in (".git",)]
        dest = os.path.join(out, *parts)
        os.makedirs(dest, exist_ok=True)
        for f in fnames:
            shutil.copy2(os.path.join(root, f), os.path.join(dest, f))
        has_index = "index.html" in fnames
        if not parts:
            shutil.copy2(homepage, os.path.join(dest, "index.html"))
        elif not has_index:
            entries = [(True, d) for d in dnames] + [(False, f) for f in fnames]
            with open(os.path.join(dest, "index.html"), "w", encoding="utf-8") as fh:
                fh.write(gen_index(parts, entries, repo))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("repo"); ap.add_argument("out"); ap.add_argument("homepage")
    a = ap.parse_args()
    build(a.repo, a.out, a.homepage)
    n = sum(len(fs) for _, _, fs in os.walk(a.out))
    print(f"built {n} files into {a.out}")
