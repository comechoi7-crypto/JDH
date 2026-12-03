"""12월 자료집 HWP(hwp5html 결과 index.xhtml)에서 웹페이지용 원문을 뽑아 JSON으로 저장한다.

사용: python3 -I tools/extract_2612.py <index.xhtml> <출력.json>
- 공부발표: 문단/줄바꿈 그대로(원문 보존)
- 의견제출 7건: 표의 칸별 문단
- 안건(운영계획) 본문: 줄 목록
"""
import json, sys
from lxml import etree
X = '{http://www.w3.org/1999/xhtml}'
t = etree.parse(sys.argv[1])

def ptext(p):
    s = []
    def rec(e, top=False):
        if e.tag == X + 'br':
            s.append('\n')
        elif e.tag == X + 'table':
            pass
        else:
            if e.text: s.append(e.text)
            for c in e: rec(c)
        if e.tail and not top: s.append(e.tail)
    rec(p, True)
    return ''.join(s).replace('\r', '')

# 본문(표 밖) 문단 목록
flat = []
def walk(el):
    for c in el:
        tag = etree.QName(c).localname
        if tag == 'table':
            flat.append('<<TABLE>>')
        elif tag == 'p':
            if c.find('.//' + X + 'table') is not None:
                walk(c)
            else:
                flat.append(ptext(c))
        else:
            walk(c)
walk(t.getroot())

def between(a, b):
    i = next(k for k, s in enumerate(flat) if s.strip().startswith(a))
    j = next(k for k in range(i + 1, len(flat)) if flat[k].strip().startswith(b))
    return flat[i:j]

def cells(tb):
    rows = []
    for tr in tb.iter(X + 'tr'):
        row = []
        for td in tr:
            if etree.QName(td).localname in ('td', 'th'):
                row.append([ptext(p) for p in td.iter(X + 'p')])
        rows.append(row)
    return rows

tabs = list(t.iter(X + 'table'))
out = {
    'essay_mo': between('작은 힘이 쌓이고', '미제출'),
    'essay_jeong': between('잔디에 단풍 들다', '미제출'),
    'opinions': [cells(tabs[i]) for i in range(4, 11)],
    'plan1': between('◎ 출가교화단 운영 목표', '2. 원기 112년 정단회 운영계획'),
    'plan2': between('가. 정단회 회순', '나. 순회 정단회 운영'),
}
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
