#!/usr/bin/env python3
"""第二大腦學院（www.2ndbrain.tw）sitemap.xml 產生器（2026-12-28 GEO #11）。
lastmod 取各頁面檔案在 git 中最後一次修改的日期（台北時間）；若檔案有尚未提交的變更，則用今天日期。
只列網頁（與 2026-11-16 起的 sitemap 相同，不含 llms.txt）。可重複執行，內容相同時輸出不變。
用法：python3 update_sitemap.py [repo 路徑]   （預設 /workspace/domswitch/second-brain-academy）
之後修改任何頁面並提交前，先執行本程式，sitemap 就會同步反映真實修改日。"""
import os, sys, subprocess, datetime, re
R = sys.argv[1] if len(sys.argv) > 1 else '/workspace/domswitch/second-brain-academy'
B = 'https://www.2ndbrain.tw'
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
def git(*a):
    return subprocess.run(['git', '-C', R, *a], capture_output=True, text=True).stdout
pages = []
for root, dirs, files in os.walk(R):
    dirs[:] = [d for d in dirs if d != '.git']
    for f in files:
        if f.endswith('.html') and '.bak' not in f:
            pages.append(os.path.relpath(os.path.join(root, f), R))
pages.sort(key=lambda p: (p != 'index.html', p))
dirty = set(l[3:].strip() for l in git('status', '--porcelain').splitlines())
rows = []
for p in pages:
    if p in dirty or not git('ls-files', '--', p).strip():
        d = TODAY
    else:
        d = git('log', '-1', '--format=%cd', '--date=format-local:%Y-%m-%d', '--', p).strip() or TODAY
    loc = '/' if p == 'index.html' else '/' + p
    pr = '1.0' if loc == '/' else '0.7'
    rows.append(f'<url><loc>{B}{loc}</loc><lastmod>{d}</lastmod><priority>{pr}</priority></url>')
xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(rows) + '\n</urlset>\n'
old = open(os.path.join(R, 'sitemap.xml'), encoding='utf-8').read() if os.path.exists(os.path.join(R, 'sitemap.xml')) else ''
if xml != old:
    open(os.path.join(R, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)
print(f'sitemap：{len(rows)} 頁，最新 lastmod {max(re.findall(r"<lastmod>([^<]*)", xml))}，' + ('已更新' if xml != old else '無變動'))
