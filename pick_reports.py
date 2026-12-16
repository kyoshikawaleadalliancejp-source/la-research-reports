# noteの新着（RSS）から「公開レポート」に出す3記事を選び、reports.json に書き出す。
# 決まり：レポートだけ（案内記事は除く）／同じシリーズは最新の1本だけ／新しい順に3つ。
# 取得できない・3つそろわないときは、前回の reports.json を残したまま終わる。
# 使い方： python pick_reports.py [出力先]   （追加のインストールは不要）
import html, json, os, re, sys, unicodedata, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

RSS = 'https://note.com/la_research_jpn/rss'
REPORT_MARK = '自主調査レポート'          # レポート記事の冒頭に必ずある言葉。案内記事にはない
SERIES = ['プロサッカーチームのSNS分析', '映画SNS定点', '牛丼チェーン', 'マクドナルドSNS分析',
          'フェス投稿量調査', 'コラボSNS反響分析', '百貨店', '個人情報漏洩SNS話題量ランキング']  # 新しいシリーズが始まったら足す
COUNT = 3

def series(title):
    t = unicodedata.normalize('NFKC', title)
    for s in SERIES:
        if s in t: return s
    return re.sub(r'[\d\s,./-]+', '', t)   # 一覧にないものは、数字だけ違う題名を同じシリーズとみなす

def pick(xml):
    out, seen = [], set()
    items = []
    for i in ET.fromstring(xml).iter('item'):
        g = lambda k: (i.findtext(k) or '').strip()
        thumb = next(((e.text or '').strip() for e in i if e.tag.endswith('}thumbnail')), '')
        items.append((parsedate_to_datetime(g('pubDate')), html.unescape(g('title')), g('link'), thumb, g('description')))
    for d, title, url, thumb, desc in sorted(items, key=lambda x: x[0], reverse=True):
        if REPORT_MARK not in desc: continue
        if not url.startswith('https://note.com/') or not thumb.startswith('https://assets.st-note.com/'): continue
        k = series(title)
        if k in seen: continue
        seen.add(k); out.append({'title': title, 'url': url, 'date': d.strftime('%Y-%m-%d'), 'image': thumb})
        if len(out) == COUNT: break
    return out

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reports.json')
    try:
        with urllib.request.urlopen(RSS, timeout=30) as r: out = pick(r.read())
    except Exception as e:
        sys.exit(f'取得できませんでした。前回の内容を残します：{e}')
    if len(out) < COUNT: sys.exit(f'{len(out)}件しか選べませんでした。前回の内容を残します')
    with open(path + '.tmp', 'w', encoding='utf-8', newline='\n') as f: json.dump(out, f, ensure_ascii=False, indent=1)
    os.replace(path + '.tmp', path)
    for x in out: print(x['date'], x['title'], x['url'])

if __name__ == '__main__': main()
