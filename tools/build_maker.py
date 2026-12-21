#!/usr/bin/env python3
"""index.html + assets/ + tools/maker_ui.html  ->  maker.html (단독 실행 파일)
사용법:  python3 tools/build_maker.py
"""
import base64, json, mimetypes, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def uri(rel):
    p = os.path.join(ROOT, rel)
    mt = {'.webp':'image/webp','.woff2':'font/woff2','.ttf':'font/ttf','.otf':'font/otf','.svg':'image/svg+xml'}[os.path.splitext(rel)[1]]
    return f'data:{mt};base64,' + base64.b64encode(open(p,'rb').read()).decode()

html = open(os.path.join(ROOT,'index.html'), encoding='utf8').read()

# 1) 라벨 이미지(JS에서 이름을 조합해서 불러오는 것)
labels = {k: uri(f'assets/label-{k}.webp') for k in ['date','time','place','dress']}
a = 'src="assets/label-${f}.webp"'
assert a in html
html = html.replace(a, 'src="${LB[f]}"')
html = html.replace("const NS = 'http://www.w3.org/2000/svg';", "const LB = %s;\nconst NS = 'http://www.w3.org/2000/svg';" % json.dumps(labels), 1)

# 2) 나머지 assets/… 는 전부 data URI 로
used = set(re.findall(r'assets/[A-Za-z0-9_\-./]+\.(?:webp|woff2|ttf|otf)', html))
for rel in sorted(used, key=len, reverse=True):
    if not os.path.exists(os.path.join(ROOT, rel)):      # classique-script 처럼 아직 없는 폰트는 그대로 둠
        continue
    html = html.replace(rel, uri(rel))

# 3) 공유/검색용 메타 제거 (내 사이트 주소가 남지 않도록)
html = re.sub(r'<meta (?:property="og:[^"]*"|name="twitter:[^"]*"|name="claude:search")[^>]*>\n?', '', html)

ui = open(os.path.join(ROOT, 'tools', 'maker_ui.html'), encoding='utf8').read()
for rel in set(re.findall(r'assets/[A-Za-z0-9_\-./]+\.(?:webp|woff2|ttf)', ui)):
    ui = ui.replace(rel, uri(rel))
tpl = json.dumps(html).replace('<', '\\u003c')
assert '/*__TEMPLATE__*/' in ui
out = ui.replace('/*__TEMPLATE__*/', 'const TPL = ' + tpl + ';')
open(os.path.join(ROOT, 'maker.html'), 'w', encoding='utf8').write(out)
print('maker.html', round(len(out) / 1024), 'KB')
