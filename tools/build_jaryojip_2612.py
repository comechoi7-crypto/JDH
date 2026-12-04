"""원기111년 12월 정단회 자료집 웹페이지(/jaryojip/index.html)를 만든다.

사용: python3 -I tools/build_jaryojip_2612.py <저장소 경로>
재료(모두 tools/ 안):
- src_2612.json        : extract_2612.py로 HWP에서 뽑은 원문(공부발표·의견제출·운영계획)
- jaryojip_base.css    : 11월 자료집과 같은 디자인
- jaryojip_base.js     : 탭·이전/다음 글·피드백 스크립트(11월과 같음)
- jaryojip_fb.html     : 하단 의견 남기기 폼
- jeolbu_motion.html   : 회순 '절부합절'·'절부분급'을 누르면 모션그래픽 재생 (영상: /JDH/assets/)
- jaryojip_side.css/js : 왼쪽 따라다니는 목차(PC 사이드바, 휴대폰은 '목차' 버튼 → 서랍)
그림(jaryojip/ 안): emblem.png, hd-cal-1203.jpg(항단훈련단회 일정(안), sik/hangdan112/schedule/a4.jpg), sb-page.jpg(신분검사 페이지 변경)
"""
import html, json, os, re, sys

repo = sys.argv[1]
T = lambda *p: os.path.join(repo, 'tools', *p)
src = json.load(open(T('src_2612.json'), encoding='utf-8'))
css = open(T('jaryojip_base.css'), encoding='utf-8').read() + open(T('jaryojip_side.css'), encoding='utf-8').read()
js = open(T('jaryojip_side.js'), encoding='utf-8').read() + open(T('jaryojip_base.js'), encoding='utf-8').read()  # 왼쪽 목차를 먼저 만들어야 이름(.nm) 클릭이 함께 걸린다
fb = open(T('jaryojip_fb.html'), encoding='utf-8').read()
E = html.escape

# ───────── 공부발표 (원문 그대로) ─────────
def essay_parts(paras):
    lines = []
    for p in paras:
        parts = p.split('\n')
        for k, ln in enumerate(parts):
            lines.append(ln)
    # 제목 · 작성자
    nonblank = [l for l in lines if l.strip()]
    title, by = nonblank[0].strip(), nonblank[1].strip()
    i = lines.index(next(l for l in lines if l.strip() == by)) + 1
    body, chk, inchk, label = [], [], False, '상시일기'
    for ln in lines[i:]:
        if ln.strip() in ('<상시일기>', '수행 기록'):
            inchk = True
            label = ln.strip().strip('<>')
            continue
        (chk if inchk else body).append(ln)
    out, gap = [], False
    for ln in body:
        if not ln.strip():
            gap = bool(out)
            continue
        out.append('<p%s>%s</p>' % (' class="gap"' if gap else '', E(ln.strip())))
        gap = False
    chk = [E(l.strip()) for l in chk if l.strip()]
    return title, by, '\n'.join(out), '<br>'.join(chk), label

ESSAYS = [  # (id, 이름, 원문키 또는 None=미제출, 작성자 표기)
    ('a1', '모경희', 'essay_mo'),
    ('a2', '김도천', 'essay_kim'),
    ('a3', '정상덕', 'essay_jeong'),
    ('a4', '유형진', None, '간항 2단 유형진 단원'),
]
info = {}
for e in ESSAYS:
    if e[2]:
        info[e[0]] = essay_parts(src[e[2]])
order = [e for e in ESSAYS if e[2]]  # 이전/다음 글은 제출된 글끼리 잇는다

def essay_html(e):
    eid, name = e[0], e[1]
    hid = '' if eid == 'a1' else ' hidden'
    if not e[2]:
        return f'''<article class="panel essay" id="{eid}" role="tabpanel" aria-labelledby="t-{eid}"{hid}>
  <div class="by" style="text-align:center;margin:6px 0 10px">{E(e[3])}</div>
  <p class="nosub">원고 미제출</p>
  <button class="totop" data-top="1">↑ 발표자 목록으로</button>
</article>'''
    title, by, body, chk, label = info[eid]
    k = [x[0] for x in order].index(eid)
    prev = order[k - 1] if k > 0 else None
    nxt = order[k + 1] if k + 1 < len(order) else None
    pv = f'<button class="pg prev" data-go="{prev[0]}"><small>‹ 이전 글</small><b>{prev[1]}</b></button>' if prev else '<span></span>'
    nx = (f'<button class="pg next" data-go="{nxt[0]}"><small>다음 글 ›</small><b>{nxt[1]} · {E(info[nxt[0]][0])}</b></button>'
          if nxt else '<span></span>')
    return f'''<article class="panel essay" id="{eid}" role="tabpanel" aria-labelledby="t-{eid}"{hid}>
  <h3 class="et">{E(title)}</h3>
  <div class="by">{E(by)}</div>
  <div class="ebody">
{body}
  </div>
  <div class="chk"><b>[{label}]</b><div>{chk}</div></div>
  <div class="pager">{pv}{nx}</div>
  <button class="totop" data-top="1">↑ 발표자 목록으로</button>
</article>'''

tabs_html = '\n'.join(
    f'<button role="tab" aria-selected="{"true" if e[0]=="a1" else "false"}" aria-controls="{e[0]}" id="t-{e[0]}">{e[1]}{"" if e[2] else " <small>(미제출)</small>"}</button>'
    for e in ESSAYS)
essays_html = '\n'.join(essay_html(e) for e in ESSAYS)

# ───────── 의견제출 7건 ─────────
def clean(s):
    return s.replace('​', '').replace('\r', '')

def paras_html(cell, merge=False):
    """칸 안 문단 → <p>. 빈 문단은 문단 사이 여백. merge=True면 붙여넣기로 끊긴 줄을 잇는다."""
    items = []
    for p in cell:
        for ln in clean(p).split('\n'):
            items.append(ln)
    groups, cur = [], []
    for ln in items:
        if not ln.strip():
            if cur: groups.append(cur); cur = []
            continue
        cur.append(ln)
    if cur: groups.append(cur)
    out = []
    for g in groups:
        if merge:
            s = ''
            for ln in g:
                if s and not s.endswith(' ') and re.search(r'[가-힣]$', s) and re.match(r'[가-힣]', ln):
                    s += ln  # 단어 중간에서 끊긴 줄
                elif s and not s.endswith(' '):
                    s += ' ' + ln
                else:
                    s += ln
            g = [s]
        for ln in g:
            t = ln.strip()
            if re.fullmatch(r'<[^<>]+>', t):
                out.append(f'<p class="who">{E(t)}</p>')
            else:
                out.append(f'<p>{E(t)}</p>')
    return '\n'.join(out)

LABELS = {'제 목': None, '제안이유': '제안 이유', '제 안 이 유': '제안 이유', '주요내용': '주요 내용',
          '주 요 내 용': '주요 내용', '기대효과': '기대 효과', '기 대 효 과': '기대 효과'}
op_cards, op_list = [], []
for n, rows in enumerate(src['opinions'], 1):
    who = clean(rows[0][3][0]).strip()
    title, dept, secs = '', '', []
    for r in rows[1:]:
        texts = [clean(' '.join(c)).strip() for c in r]
        if len(r) == 2 and texts[0] in ('제 목', '제목'):
            title = texts[1]
            continue
        if len(r) == 3:  # 신·구조문 대조비 (첫 칸 빈칸)
            lab, cell = '신·구조문 대조비 (교헌·교규·교령)', r[2]
            secs.append((lab, paras_html(cell), False))
            continue
        lab = texts[0]
        if lab.startswith('관련'):
            dept = re.search(r'\((.*)\)', lab).group(1).replace(',', ', ')
            secs.append((f'관련부서 답변 ({dept})', paras_html(r[1], merge=(n == 2)), True))
        else:
            secs.append((LABELS.get(lab, lab), paras_html(r[1]), False))
    body = '\n'.join(
        f'<div class="op-sec{" ans" if ans else ""}"><h5>{E(lab)}</h5>\n{h}</div>' for lab, h, ans in secs)
    op_cards.append(f'''<details class="op" id="o{n}">
  <summary><span class="no">{n}</span><span class="ot"><b>{E(title)}</b><small>{E(who)}</small><em>{E(dept)}</em></span></summary>
  <div class="op-body">
{body}
  </div>
</details>''')
    op_list.append(f'<li><a href="#o{n}" data-open="o{n}"><span class="no">{n}</span><span><b>{E(title)}</b><small>{E(who.split(" (")[0])} · {E(dept)}</small></span></a></li>')

# ───────── 운영계획(안) 줄 → HTML ─────────
RED = {'사) 항단장은 항단훈련단회 일정을 조율하여 수위단회사무처에 전달한다.', '④ 교단현안 문제',
       '의견제출은 경중에 따라 각단회→항단회→의견제출심의위원회→정단회를 거쳐 최종 처리한다.'}
STRIKE = {'2) 의견제출은 경중에 따라 올리는데(각단회→항단회→정단회) 최종처리 후 교단에 끼친 공로에 따라 시상 및 성적(공부·사업)에 반영한다.'}

def plan_html(lines):
    out, in_goal = [], False
    for raw in lines:
        s = re.sub(r'\s+', ' ', clean(raw)).strip()
        s = s.replace(',정기일기', ', 정기일기').replace('\u2024', '·').replace('\u02d1', '·')
        if not s:
            in_goal = False
            continue
        if s.startswith('◎'):
            out.append(['pg-h', s[1:].strip()]); in_goal = True; continue
        if in_goal:
            out.append(['pg-goal', s]); continue
        if re.match(r'^\d+\. ', s):
            cls = 'pl0'
        elif re.match(r'^[가-하]\. ', s) or s.startswith('참고)'):
            cls = 'pl1'
        elif re.match(r'^\d+\) ', s):
            cls = 'pl2'
        elif re.match(r'^[가-하]\) ', s):
            cls = 'pl3'
        elif re.match(r'^[①-⑳]', s):
            # 앞 줄 안에 이미 ①이 있으면 이어 쓰기(발표내용 ①②③)
            if out and re.search(r'[①-⑳]', out[-1][1]) and not re.match(r'^[①-⑳]', out[-1][1]):
                out[-1][1] += '\n' + s; continue
            cls = 'pl4'
        elif s[0] in '※*':
            cls = 'pnote'
        else:
            # 표지 없는 줄: 문장이 끝나지 않은 앞 줄에 잇거나, 괄호·단서는 줄바꿈으로 잇는다
            if out and out[-1][0] in ('pl2', 'pl3', 'pnote', 'pl4', 'ptext') and (
                    s.startswith('(') or s.startswith('단,') or s in RED or not re.search(r'[.)]$', out[-1][1])):
                sep = ' ' if not re.search(r'[.)]$', out[-1][1]) and not s.startswith('(') and s not in RED else '\n'
                out[-1][1] += sep + s
                continue
            cls = 'ptext'
        out.append([cls, s])
    res = []
    for cls, s in out:
        parts = s.split('\n')
        h = []
        for p in parts:
            if p in RED:
                h.append(f'<ins>{E(p)}</ins>')
            elif p in STRIKE:
                h.append(f'<del>{E(p)}</del>')
            else:
                h.append(E(p))
        res.append(f'<p class="{cls}">' + '<br>'.join(h) + '</p>')
    return '\n'.join(res)

plan1 = plan_html(src['plan1'])
plan2 = plan_html(src['plan2'])

# ───────── 고정 표 ─────────
def table(head, rows, cls='tb'):
    th = ''.join(f'<th>{h}</th>' for h in head)
    tr = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tbw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'

def half_table(head, rows):
    """월별 표를 1~6월 / 7~12월 두 덩이로 나눈다(넓은 화면에선 나란히, 휴대폰에선 위아래)."""
    def mon(m):
        return m if m.endswith('월') else m + '월'
    a, b = rows[:6], rows[6:]
    def one(cap, rr):
        rr = [(f'<b>{mon(r[0])}</b>',) + tuple(r[1:]) for r in rr]
        th = ''.join(f'<th>{h}</th>' for h in head)
        tr = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rr)
        return f'<div class="half"><div class="hcap">{cap}</div><table class="tb mt"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'
    return '<div class="halves">' + one('1월 ~ 6월', a) + one('7월 ~ 12월', b) + '</div>'

# 출가교화단보 월호별 색(단보 표지 색 체계)
MONTH_COLOR = {'1월': '#A23B3B', '2월': '#5B4B8A', '3월': '#4F7A2E', '4월': '#9A6512', '5월': '#B5476F',
               '6월': '#4E6578', '7월': '#2B7180', '9월': '#2C4A7A', '10월': '#A0522D', '11월': '#7A5C3E',
               '12월': '#5F7FAE'}

def tiles(rows):
    """짧은 월별 목록을 작은 칸 12개로(넓은 화면 6칸×2줄, 휴대폰 3칸×4줄)."""
    out = []
    for r in rows:
        m = r[0] if r[0].endswith('월') else r[0] + '월'
        off = ' off' if r[1] in ('휴간', '휴 회') else ''
        sub = f'<small>{r[2]}</small>' if len(r) > 2 and r[2] else ''
        c = MONTH_COLOR.get(m) if not off else None
        st = f' style="--mc:{c}"' if c else ''
        out.append(f'<div class="tl{off}{" mc" if c else ""}"{st}><em>{m}</em><b>{r[1]}</b>{sub}</div>')
    return '<div class="tiles">' + ''.join(out) + '</div>'

HANG = [('1', '이항1단, 이항2단, 곤항1단, 곤항2단'), ('2', '건항1단, 건항2단, 감항1단, 감항2단'),
        ('3', '간항1단, 간항2단, 진항1단, 진항2단'), ('4', '손항1단, 손항2단, 이항1단, 이항2단'),
        ('5', '곤항1단, 곤항2단, 태항1단, 태항2단'), ('6', '건항1단, 건항2단, 감항1단, 감항2단'),
        ('7', '간항1단, 간항2단, 진항1단, 진항2단'), ('8', '휴 회'),
        ('9', '손항1단, 손항2단, 태항1단, 태항2단'), ('10', '이항1단, 이항2단, 곤항1단, 곤항2단'),
        ('11', '건항1단, 건항2단, 태항1단, 태항2단'), ('12', '감항1단, 감항2단, 간항1단, 간항2단')]
GBD = [('1', '이형덕, 양제우, 이귀인, 강덕제'), ('2', '민성효, 전도연, 오은도, 김선명'),
       ('3', '양원석, 백광문, 박중훈, 이경열'), ('4', '나상호, 오정도, 모경희, 김도천'),
       ('5', '정상덕, 유형진, 이형덕, 양제우'), ('6', '이귀인, 강덕제, 민성효, 전도연'),
       ('7', '오은도, 김선명, 양원석, 백광문'), ('8', '휴 회'),
       ('9', '박중훈, 이경열, 나상호, 오정도'), ('10', '모경희, 김도천, 정상덕, 유형진'),
       ('11', '이형덕, 양제우, 이귀인, 강덕제'), ('12', '민성효, 전도연, 오은도, 김선명')]
SCHED = [  # 월, 일, 요일, 장소, 시간, [주요 안건]
    ('1', '13', '수', '수위단회 회의실', '오전 9시', ['교화단 운영 및 활동 관련', '항단훈련단회 중점 점검사항 설정']),
    ('2', '3', '수', '수위단회 회의실', '오후 1시', ['교화단 운영 및 활동 관련', '항단훈련단회 시행안내']),
    ('3', '10', '수', '수위단회 회의실', '오전 9시', ['교화단 운영 및 활동 관련']),
    ('4', '6~7', '화~수', '제주국제마음센터', '오후 1시', ['교화단 운영 및 활동 관련']),
    ('5', '19', '수', '수위단회 회의실', '오후 1시', ['교화단 운영 및 활동 관련']),
    ('6', '9', '수', '수위단회 회의실', '오후 1시', ['교화단 운영 및 활동 관련', '항단훈련단회', '총단회 우수교화단 활동 추천 안내', '총단회 활불상 추천 안내']),
    ('7', '14', '수', '수위단회 회의실', '오전 9시', ['교화단 운영 및 활동 관련', '출가교화단 총단회 사례담 발표자 선정', '출가교화단 총단회 시상 확정', '총단회 교정협의건 확정']),
    ('8', '', '', '', '', ['정단회 휴회']),
    ('9', '8', '수', '수위단회 회의실', '오후 1시', ['항단훈련단회 결과보고', '교화단 운영 및 활동 관련']),
    ('9', '22', '수', '반백년기념관', '오전 10시 30분', ['출가교화단 총단회']),
    ('10', '13', '수', '수위단회 회의실', '오전 9시', ['교화단 운영 및 활동 관련']),
    ('11', '9', '화', '수위단회 회의실', '오전 9시', ['교화단 운영 및 활동 관련']),
    ('12', '8', '수', '수위단회 회의실', '오후 1시', ['교화단 운영 및 활동 관련', '원기 113년 출가교화단 운영계획(안) 심의', '원기 113년 정단회 운영계획(안) 심의']),
]
ROUTINE = '교화단 운영 및 활동 관련'
def sched_card(m, d, w, pl, tm, items):
    if not d:  # 휴회
        return (f'<div class="sc off"><div class="sd"><em class="mo">{m}월</em><b>–</b></div>'
                f'<div class="sb"><div class="sx">정단회 휴회</div></div></div>')
    special = [x for x in items if x != ROUTINE]
    kind = ' hi' if pl != '수위단회 회의실' else ''
    tag = ''
    if '제주' in pl: tag = '<span class="stag">순회 정단회</span>'
    if '총단회' in ''.join(items) and '반백년' in pl: tag = '<span class="stag">총단회</span>'
    dd = d.replace('~', '<i>~</i>')
    lis = ''.join(f'<li>{x}</li>' for x in special)
    rt = f'<div class="srt">{ROUTINE}</div>' if ROUTINE in items else ''
    return (f'<div class="sc{kind}"><div class="sd"><em class="mo">{m}월</em><b>{dd}</b><small>{w}</small></div>'
            f'<div class="sb"><div class="sp">{tag}<span>{tm}</span><span>{pl}</span></div>'
            + (f'<ul>{lis}</ul>' if lis else '') + rt + '</div></div>')
first = [c for c in SCHED if int(c[0]) <= 6]
second = [c for c in SCHED if int(c[0]) > 6]
sched_html = ('<div class="halves">'
              '<div class="scol"><div class="hcap">1월 ~ 6월</div><div class="sched">' + ''.join(sched_card(*c) for c in first) + '</div></div>'
              '<div class="scol"><div class="hcap">7월 ~ 12월</div><div class="sched">' + ''.join(sched_card(*c) for c in second) + '</div></div>'
              '</div>')

GYORI = [('1', '일원상의 신앙', '김도천'), ('2', '일원상의 수행', '정상덕'), ('3', '일원상 서원문', '유형진'),
         ('4', '일원상 법어', '이형덕'), ('5', '게송', '양제우'), ('6', '천지은', '이귀인'),
         ('7', '부모은', '강덕제'), ('8', '휴간', ''), ('9', '동포은', '민성효'), ('10', '법률은', '전도연'),
         ('11', '자력양성', '오은도'), ('12', '지자본위', '김선명')]
DBG = [('1월', '감항 2단'), ('2월', '간항 1단'), ('3월', '간항 2단'), ('4월', '진항 1단'), ('5월', '진항 2단'),
       ('6월', '손항 1단'), ('7월', '손항 2단'), ('8월', '휴간'), ('9월', '이항 1단'), ('10월', '이항 2단'),
       ('11월', '곤항 1단'), ('12월', '곤항 2단')]

# 항단훈련단회 가안 (그림 내용을 날짜순으로 옮김)
HD = [  # sik/hangdan112/schedule 일정(안) 12/3 조정 반영
      ('5/22(토)', '이항2단', '총부', '9시', '상임중앙'), ('5/24(월)', '간항1단', '대전충남/충북', '14시', '상임중앙'),
      ('5/26(수)', '이항1단', '중앙', '10시', '상임중앙'), ('5/28(금)', '감항2단', '경기인천', '10시', '중앙'),
      ('5/29(토)', '진항2단', '총부', '9시', '중앙'), ('6/4(금)', '태항1단', '전북', '14시', '상임중앙'),
      ('6/5(토)', '건항1단', '총부', '9시', '상임중앙'), ('6/5(토)', '건항2단', '총부', '14시', '상임중앙'),
      ('6/7(월)', '곤항2단', '영광/제주', '10시', '상임중앙'), ('6/10(목)', '진항1단', '대구경북', '14시', '중앙'),
      ('6/11(금)', '손항2단', '부산울산', '10시', '중앙'), ('6/12(토)', '손항1단', '경남', '10시', '중앙'),
      ('6/14(월)', '곤항1단', '광주전남', '10시', '중앙'), ('6/25(금)', '감항1단', '서울', '14시', '중앙'),
      ('6/26(토)', '간항2단', '총부', '9시', '중앙'), ('7/8(목)', '태항2단', '전북', '14시', '상임중앙')]
hd_rows = [(d, f'<b>{h}</b>', p, t, c) for d, h, p, t, c in HD]

TOPIC = [('공부', '상시일기 점검 체계<br>마음공부 실천법'),
         ('교화', '교화단 활성화<br>지역·기관 교화 연계<br>교당 중심 교화 자립'),
         ('친애', '마음 살림<br>관계 회복<br>단원 간 신뢰 회복'),
         ('교단현황', '정보 공유 기준<br>의견제출안 제도화<br>교단 정책 질의 대응 체계<br>언론·법적 이슈 대응'),
         ('기 타', '')]

ACC = '''<div class="tbw"><table class="tb acc">
<colgroup><col class="k1"><col class="k2"><col><col class="cn"><col class="cn"></colgroup>
<thead><tr><th>구분</th><th colspan="2">내용</th><th class="n">입금</th><th class="n">출금</th></tr></thead>
<tbody>
<tr><th>이월금</th><td colspan="2">원기 111년 이월금</td><td class="n">13,403,055</td><td class="n">0</td></tr>
<tr><th rowspan="2">수입</th><td colspan="2">1월 ~ 12월 단비<br><small>단장 월 40만원 (4,800,000)<br>단원 18명 월 5만원 (10,800,000)</small></td><td class="n">15,600,000</td><td class="n">0</td></tr>
<tr><td colspan="2">이자수입</td><td class="n">8,069</td><td class="n">0</td></tr>
<tr><th rowspan="5">지출</th><td colspan="2">종법사님 유럽교구 순방 시봉금</td><td class="n"></td><td class="n">10,000,000</td></tr>
<tr><td rowspan="3" class="grp">원기 111년<br>순회 정단회</td><td>6월 순회 정단회 헌공금</td><td class="n"></td><td class="n">5,000,000</td></tr>
<tr><td>거제훈련원 헌공금</td><td class="n"></td><td class="n">100,000</td></tr>
<tr><td>앰프 출장비(거제훈련원)</td><td class="n"></td><td class="n">200,000</td></tr>
<tr><td colspan="2">종법사님 시봉금</td><td class="n"></td><td class="n">2,000,000</td></tr>
<tr class="sum"><th colspan="3">합계</th><td class="n">29,011,124</td><td class="n">17,300,000</td></tr>
<tr><th colspan="3">지출예정액</th><td class="n"></td><td class="n"></td></tr>
<tr class="sum"><th colspan="3">잔금</th><td class="n" colspan="2">11,711,124</td></tr>
</tbody></table></div>'''

EXTRA_CSS = '''
  /* 회화 주제 의견: 카톡 보내기·양식 복사 (PC 오른쪽 / 휴대폰 표 아래) */
  .topicbox{position:relative}
  .sendside{margin-top:16px}
  .sendin{display:grid;gap:8px}
  .sendside .sst{font-size:12.5px;font-weight:700;color:var(--warm);letter-spacing:.06em}
  .sbtn{display:flex;align-items:center;gap:12px;width:100%;text-align:left;font:inherit;border:0;border-radius:12px;padding:12px 14px;cursor:pointer;text-decoration:none}
  .sbtn .ic{font-size:20px;line-height:1}
  .sbtn b{display:block;font-size:15px}
  .sbtn small{display:block;font-size:12.5px;opacity:.8;margin-top:1px}
  .sbtn.kakao{background:#fee500;color:#191919}
  .sbtn.copy{background:var(--card);color:var(--ink);border:1px solid var(--line)}
  .sbtn.copy.done{background:#e3f2ea;border-color:#e3f2ea;color:#2f6b49}
  pre.form{white-space:pre-wrap;font:inherit;font-size:13.5px;line-height:1.6;background:var(--card);border:1px dashed #c9ced4;border-radius:10px;padding:10px 12px;margin:0;color:var(--sub)}
  @media(min-width:1120px){
    .sendside{position:absolute;top:0;bottom:0;left:calc(100% + 22px);width:250px;margin:0}
    .sendin{position:sticky;top:24px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 12px}
  }

  .tabs button small{font-size:11.5px;opacity:.8}
  .nosub{text-align:center;color:var(--sub);background:var(--bg);border-radius:10px;padding:26px 10px;margin:4px 0 14px;font-size:15px}
  .ord3{grid-template-columns:repeat(2,1fr)}
  .tbw{overflow-x:auto;margin:8px 0 4px}
  table.tb{width:100%;border-collapse:collapse;background:var(--card);font-size:14px;border:1px solid var(--line);border-radius:10px;overflow:hidden}
  .tb th,.tb td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
  .tb thead th{background:var(--soft);color:var(--accent);font-size:13.5px;white-space:nowrap}
  .tb tbody th{background:#fafaf7;font-weight:600;white-space:nowrap}
  .tb td.c,.tb th.c{text-align:center;white-space:nowrap}
  .tb td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
  .tb tr.sum td,.tb tr.sum th{font-weight:700;background:var(--soft)}
  .tb small{color:var(--sub);font-size:12.5px}
  .hdt th,.hdt td{white-space:nowrap;padding:8px 8px}
  @media(max-width:520px){.hdt th,.hdt td{font-size:13px;padding:7px 5px}}
  .halves{display:grid;grid-template-columns:1fr;gap:12px;margin:8px 0 4px}
  @media(min-width:620px){.halves{grid-template-columns:1fr 1fr}}
  #opbar{position:fixed;z-index:8;right:16px;bottom:16px;display:flex;flex-direction:column;gap:6px;background:rgba(255,255,255,.96);border:1px solid var(--line);border-radius:14px;padding:10px;box-shadow:0 6px 20px rgba(30,58,95,.18)}
  #opbar[hidden]{display:none}
  #opbar .ob-t{font-size:12px;font-weight:700;color:var(--warm);text-align:center}
  #opbar button{font:inherit;font-size:14px;font-weight:600;border:0;border-radius:9px;padding:9px 14px;cursor:pointer;white-space:nowrap}
  #opbar [data-all="open"]{background:var(--accent);color:#fff}
  #opbar [data-all="close"]{background:var(--soft);color:var(--accent)}
  @media(min-width:1000px){#opbar{right:auto;left:calc(50% + 400px);top:50%;bottom:auto;transform:translateY(-50%)}}
  @media(max-width:560px){#opbar{flex-direction:row;align-items:center;left:12px;right:12px;bottom:12px;justify-content:center}#opbar button{flex:1;padding:10px 6px}}
  .tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:8px 0 4px}
  @media(min-width:620px){.tiles{grid-template-columns:repeat(6,1fr)}}
  .tl{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;text-align:center;padding-bottom:8px}
  .tl em{display:block;font-style:normal;background:var(--soft);color:var(--accent);font-weight:700;font-size:14px;padding:4px 0;margin-bottom:6px}
  .tl b{display:block;font-size:14.5px;line-height:1.35;padding:0 4px;word-break:keep-all}
  .tl small{display:block;font-size:12.5px;color:var(--sub);margin-top:2px}
  .tl.mc{border-color:color-mix(in srgb,var(--mc) 35%,#fff)}
  .tl.mc em{background:var(--mc);color:#fff}
  .tl.mc b{color:var(--ink)}
  .tl.off{background:transparent;border-style:dashed}
  .tl.off em{background:none;color:var(--sub)}
  .tl.off b{color:var(--sub);font-weight:400}
  .hcap{font-size:13px;font-weight:700;color:var(--warm);margin:0 0 4px 2px}
  .tb.mt th:first-child,.tb.mt td:first-child{width:52px;white-space:nowrap}
  .tb.mt td{padding:7px 10px}
  .acc{border-collapse:collapse;table-layout:fixed;border:1.5px solid #9aa6b5}
  .acc col.k1{width:15%}.acc col.k2{width:20%}.acc col.cn{width:22%}
  .acc th,.acc td{border:1px solid #d5dae1;padding:8px 9px;font-size:14px;word-break:keep-all;vertical-align:middle}
  .acc thead th{text-align:center;border-bottom:1.5px solid #9aa6b5}
  .acc thead th.n{text-align:right}
  .acc tbody th{text-align:center;background:#f3f1ea}
  .acc td.grp{background:#fafaf7;color:var(--sub);font-size:13px;text-align:center}
  .acc tr.sum th,.acc tr.sum td{border-top:1.5px solid #9aa6b5}
  .acc tr.sum th{text-align:center}
  @media(max-width:520px){.acc th,.acc td{font-size:12.5px;padding:6px 5px}.acc col.k1{width:14%}.acc col.k2{width:19%}.acc col.cn{width:24%}}
  .oplist{list-style:none;margin:0;padding:0;display:grid;gap:8px}
  .oplist a{display:flex;gap:12px;align-items:flex-start;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:11px 14px;text-decoration:none;color:var(--ink)}
  .oplist b{display:block;font-size:15px;line-height:1.45}
  .oplist small{font-size:13px;color:var(--sub)}
  .no{flex:none;width:24px;height:24px;line-height:24px;text-align:center;border-radius:50%;background:var(--warm);color:#fff;font-size:12.5px;font-weight:700;margin-top:1px}
  details.op{background:var(--card);border:1px solid var(--line);border-radius:12px;margin-bottom:10px;scroll-margin-top:64px}
  details.op>summary{list-style:none;cursor:pointer;display:flex;gap:12px;align-items:flex-start;padding:14px 16px}
  details.op>summary::-webkit-details-marker{display:none}
  details.op>summary::after{content:"펼치기 ▾";flex:none;margin-left:auto;font-size:12.5px;color:var(--accent);white-space:nowrap;padding-top:2px}
  details.op[open]>summary::after{content:"접기 ▴"}
  details.op[open]>summary{border-bottom:1px solid var(--line)}
  .ot b{display:block;font-size:15.5px;line-height:1.45}
  .ot small{display:block;font-size:13px;color:var(--sub)}
  .ot em{display:inline-block;font-style:normal;font-size:12px;font-weight:600;color:var(--accent);background:var(--soft);border-radius:99px;padding:1px 9px;margin-top:4px}
  .op-body{padding:4px 18px 18px}
  .op-sec h5{font-size:14px;color:var(--warm);margin:16px 0 6px}
  .op-sec p{font-size:14.5px;margin:0 0 7px;word-break:keep-all}
  .op-sec.ans{background:var(--soft);border-radius:10px;padding:2px 14px 8px;margin-top:16px}
  .op-sec.ans h5{color:var(--accent)}
  .op-sec p.who{font-weight:700;color:var(--accent);margin-top:10px}
  details.plan{background:var(--card);border:1px solid var(--line);border-radius:12px;margin:8px 0 6px}
  details.plan>summary{cursor:pointer;padding:13px 16px;font-weight:700;color:var(--accent);list-style:none;display:flex;justify-content:space-between;gap:10px}
  details.plan>summary::-webkit-details-marker{display:none}
  details.plan>summary::after{content:"펼치기 ▾";font-weight:400;font-size:12.5px;white-space:nowrap}
  details.plan[open]>summary::after{content:"접기 ▴"}
  .plan-body{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:6px 18px 18px;margin:8px 0 6px}
  .plan-body p{margin:0 0 5px;font-size:14.5px;word-break:keep-all}
  .plan-body .pg-h{font-weight:700;color:var(--accent);margin-top:12px}
  .plan-body .pg-goal{padding-left:14px}
  .plan-body .pl0{font-weight:700;font-size:15.5px;color:var(--accent);margin:20px 0 8px;padding-bottom:4px;border-bottom:1px solid var(--line)}
  .plan-body .pl1{font-weight:700;margin:14px 0 6px}
  .plan-body .pl2,.plan-body .ptext{padding-left:12px;text-indent:-0px}
  .plan-body .pl3{padding-left:28px}
  .plan-body .pl4{padding-left:40px}
  .plan-body .pnote{padding-left:12px;color:var(--sub);font-size:14px}
  ins{color:#c0262d;text-decoration:none;font-weight:600}
  del{color:#8a8f96;text-decoration:line-through}
  .legend{font-size:13px;color:var(--sub);margin:6px 0 2px}
  .legend ins,.legend del{font-weight:600}
  .sched{display:grid;gap:8px}
  @media(min-width:620px){.scol{display:flex;flex-direction:column}.scol .sched{flex:1;display:flex;flex-direction:column}.scol .sc{flex:1}}
  .sc{display:flex;gap:14px;align-items:flex-start;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
  .sc.hi{border:2px solid var(--warm);background:#fffaf3}
  .sc.off{background:transparent;border-style:dashed;color:var(--sub);padding:8px 14px}
  .sd{flex:none;width:62px;text-align:center;background:var(--soft);border-radius:10px;padding:0 0 6px;line-height:1.2;overflow:hidden}
  .sd .mo{display:block;font-style:normal;background:var(--accent);color:#fff;font-size:16px;font-weight:700;padding:5px 0 4px;letter-spacing:.02em}
  .sc.hi .sd .mo{background:var(--warm)}
  .sc.off .sd .mo{background:#c9ced4}
  .sc.hi .sd{background:#fbeee0}
  .sc.off .sd{background:var(--bg)}
  .sd small{display:block;font-size:12px;color:var(--sub);font-weight:600}
  .sd b{display:block;font-size:22px;color:var(--accent);margin:5px 0 1px;white-space:nowrap}
  .sd b i{font-style:normal;font-size:15px}
  .sb{flex:1;min-width:0}
  .sp{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center;font-size:14.5px;font-weight:700;color:var(--ink)}
  .sp span+span{font-weight:400;color:var(--sub);font-size:13.5px}
  .stag{background:var(--warm);color:#fff!important;font-size:12px!important;font-weight:700!important;border-radius:99px;padding:1px 9px}
  .sb ul{margin:6px 0 0;padding-left:16px;font-size:14px}
  .sb li{margin-bottom:2px}
  .srt{font-size:12.5px;color:var(--sub);margin-top:5px}
  .sx{font-size:14px;padding-top:6px}
  .fig{margin:10px 0}
  .fig img{width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:10px;background:#fff;cursor:zoom-in}
  .fig figcaption{font-size:12.5px;color:var(--sub);margin-top:4px;text-align:center}
  .steps{margin:0;padding:0;list-style:none}
  .steps li{margin-bottom:8px;font-size:15px}
  .warn{background:#fbeee0;color:#7a4a17;border-radius:10px;padding:10px 14px;font-size:14px;margin:10px 0}
  .box ul{margin:4px 0 8px;padding-left:18px}
  .box li{margin-bottom:4px}
  .h5{font-size:15px;font-weight:700;margin:16px 0 6px}
'''

page = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="googlebot" content="noindex, nofollow, noarchive">
<title>원기 111년 12월 정단회 자료집</title>
<meta property="og:title" content="원기 111년 12월 정단회 자료집">
<meta property="og:description" content="111. 12. 9(수) 오후 1시 · 수위단회 회의실">
<meta property="og:image" content="emblem.png">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>
{css}{EXTRA_CSS}</style>
</head>
<body>
<div class="wrap">

  <header class="cover">
    <div class="yr">원기 111년 12월</div>
    <div class="han">正團會</div>
    <div class="kr">정단회</div>
    <img src="emblem.png" alt="출가교화단 단 표지">
    <dl class="meta"><dt>일 시</dt><dd>111. 12. 9(수) 오후 1시</dd><dt>장 소</dt><dd>수위단회 회의실</dd></dl>
  </header>

  <nav class="toc" aria-label="목차">
    <a href="#order">회순</a><a href="#s1">Ⅰ. 항단별 상황보고</a><a href="#s2">Ⅱ. 문답·감정·해오</a><a href="#s3">Ⅲ. 의견제출안 처리</a><a href="#s4">Ⅳ. 안건 협의</a><a href="#s5">Ⅴ. 기타</a><a href="#fb">의견 남기기</a>
  </nav>

  <section id="order">
    <h2 class="sec">회 순</h2>
    <ol class="order">
      <li>출석보고</li><li>절부합절</li><li>개회</li><li>입정</li><li>심고</li><li>개회사</li>
      <li><a href="#s1">항단별 상황보고</a></li><li><a href="#s2">문답·감정·해오</a></li>
      <li><a href="#s3">의견제출안 처리</a></li><li><a href="#s4">안건 협의</a></li>
      <li><a href="#s5">기타</a></li><li>절부분급</li><li>폐회</li>
    </ol>
    <h2 class="sec">목 차</h2>
    <div class="mokcha">
      <div class="mg"><a class="mh" href="#s1">Ⅰ. 항단별 상황보고</a>
        <a href="#x-tk">1. 11월 출가교화단 특항보고</a>
        <a href="#x-hd">2. 건항1단, 건항2단, 태항1·2단</a></div>
      <div class="mg"><a class="mh" href="#s2">Ⅱ. 문답·감정·해오</a>
        <a href="#x-gb">1. 일기공부발표 – <span class="nm" data-t="a1">모경희</span>, <span class="nm" data-t="a2">김도천</span>, <span class="nm" data-t="a3">정상덕</span>, <span class="nm" data-t="a4">유형진</span></a></div>
      <div class="mg"><a class="mh" href="#s3">Ⅲ. 의견제출안 처리</a>
        <a href="#x-op1">1. 의견제출안 처리 보고</a>
        <a href="#x-op2">2. 정단회 보고건</a></div>
      <div class="mg"><a class="mh" href="#s4">Ⅳ. 안건 협의</a>
        <a href="#x-p1">1. 원기 112년 출가교화단 운영계획(안)</a>
        <a href="#x-p2">2. 원기 112년 정단회 운영계획(안)</a>
        <a href="#x-p3">3. 원기 112년 출가교화단보 발행계획(안)</a></div>
      <div class="mg"><a class="mh" href="#s5">Ⅴ. 기 타</a>
        <a href="#x-e1">1. 원기 112년 항단훈련단회 일정 안내</a>
        <a href="#x-e2">2. 신분검사 페이지 변경 사항 안내</a>
        <a href="#x-e3">3. 원기 112년 정단회 회화 주제 의견 수렴 안내</a>
        <a href="#x-e4">4. 원기 111년 정단회비 회계 내역보고</a>
        <a href="#x-e5">5. 원기 112년 1월 정단회 안내</a></div>
    </div>
  </section>

  <section id="s1">
    <h2 class="sec">Ⅰ. 항단별 상황보고</h2>
    <h3 class="sub" id="x-tk">1. 원기 111년 11월 출가교화단 특항보고</h3>

    <div class="tk"><div class="hd"><span class="hang">감항1단</span><span class="gak">제8각단 · 단장 : 홍도천</span></div>
      <h4>[교화의 본질과 AI 활용 회화, 청년교화 사례]</h4>
      <ul><li>'교화의 본질과 AI 활용'을 안건으로 회화함. AI는 본질을 대신하지 않고, 행정에 쓰는 시간을 줄여 본질에 쓸 시간을 확보하는 방편이라는 데 의견을 모음.</li>
      <li>현장 맞춤 프롬프트를 개발·보급하는 소규모 기술지원팀이 필요하다는 제안이 나옴. 원티스 등 행정 시스템의 개선 여지도 함께 짚음.</li>
      <li><span class="k">원남교당</span> : 한글날 연휴에 청년 17명과 2박 3일 정전훈련(좌선 10여 시간)을 함. 4~10월 청년 템플스테이 마지막 법회에 50여 명이 참석했고, 청년 바자회 수익 200만 원을 교당 이름으로 기부함.</li>
      <li><span class="k">역삼교당</span> : 청년법회에 2부를 만들어 문답감정해오 시간을 고정함.</li></ul></div>

    <div class="tk"><div class="hd"><span class="hang">이항1단</span><span class="gak">제4각단 · 단장 : 류응주</span></div>
      <h4>[군 장병과 복지시설 종사자를 위한 마음공부 프로그램]</h4>
      <ul><li><span class="k">군종교구</span> : 후반기 국방힐링캠프(장병 19명)에서 커피와 명상을 접목한 '커피무드라'를 처음 선보임. (사)한울안운동 후원으로 12주 핸드드립 교육과정을 바탕으로 개발함.</li>
      <li><span class="k">중도원</span> : 공익복지부 지원 사은사요 실천사업과 연계해 장애인시설 종사자를 대상으로 '1분 선·감사 찾기' 프로그램을 운영하고, 10월 23일 사업을 마무리하며 종사자 6명이 성과를 발표함.</li></ul></div>

    <div class="tk"><div class="hd"><span class="hang">손항2단</span><span class="gak">제16각단 · 단장 : 강성원</span></div>
      <h4>[울산 산업재해 희생자 합동위령제 – 종교 연합으로 봉행]</h4>
      <ul><li>울산 교무들이 힘을 모아 천주교·불교와 함께 산업재해 희생자 합동위령제를 봉행함. 울산시장이 참석함.</li>
      <li>내년부터 시 예산으로 진행하는 방향이 논의되고 있으며, 개신교 참여를 위해 목사 추천을 받음.</li>
      <li>내년 행사를 위해 비영리 단체 설립을 추진 중.</li></ul></div>

    <div class="tk"><div class="hd"><span class="hang">진항1단</span><span class="gak">제4각단 · 단장 : 하성혜</span></div>
      <h4>[영양교당 – 농촌교화와 목단강 교화의 길을 열어감]</h4>
      <ul><li>내년 여름방학에 '독립군 순례단' 10여 명이 서울–백두산–청산리–목단강을 잇는 순례를 기획하고, 교육청 예산 약 1천만 원을 확보함. 앞으로 연극 활동으로 예산 확보를 넓혀 갈 계획.</li>
      <li>농촌교화를 위해 치유농업사 국가자격시험에 도전하고 있음(11월 7일 2차 응시).</li>
      <li>교무가 공석이 되는 교당은 통합교당 체제로 운영하자는 의지를 밝힘.</li></ul></div>

    <h3 class="sub" id="x-hd">2. 항단 상황보고 : 건항 1단, 건항 2단, 태항 1·2단</h3>
    <a class="linkcard" href="../report/?v=2612"><div><b>항단 상황보고 보기</b><span>건항 1·2단, 태항 1·2단 상황보고 페이지로 이동</span></div><span class="arr">›</span></a>
  </section>

  <section id="s2">
    <h2 class="sec">Ⅱ. 문답·감정·해오</h2>
    <h3 class="sub" id="x-gb">1. 일기공부발표 – 모경희, 김도천, 정상덕, 유형진</h3>
    <div class="tabs" role="tablist">
{tabs_html}
    </div>
{essays_html}
  </section>

  <section id="s3">
    <h2 class="sec">Ⅲ. 의견제출안 처리</h2>
    <h3 class="sub" id="x-op1">1. 의견제출안 처리 보고</h3>
    <div class="box">
      <p>원기111년 11월까지 정단 상정된 의견제출 7건에 대한 처리 보고입니다. 관계부서 답변을 토대로 원기111년 4차 의견제출심의위원회(12월 2일)에서 정단회 보고 7건으로 심의 및 분류하였습니다.</p>
      <p class="note2">* 출가교화단을 통해 제출된 모든 의견제출 전문(全文)과 실무부서의 답변내용은 원티스 「출가교역자광장 – 출가교화단 – 의견제출」에서 열람, 검색하실 수 있습니다. 의견을 내시기 전에 과거 정단회에 상정된 유사 안건과 그 답변을 먼저 살펴보시면 도움이 됩니다.</p>
      <p class="note2">* 이번 4차 의견제출심의위원회에서 다룬 안건부터는 처리 결과와 관계부서 답변을 의견 작성자께 따로 안내드릴 예정입니다.</p>
    </div>
    <h3 class="sub" id="x-op2">2. 정단회 보고건</h3>
    <p>다음은 12월 정단회 보고건으로 분류된 7건의 의견제출건입니다. 각 건을 누르면 제안 내용과 관련부서 답변이 펼쳐집니다.</p>
{chr(10).join(op_cards)}
  </section>

  <section id="s4">
    <h2 class="sec">Ⅳ. 안건 협의</h2>
    <p class="legend">※ 지난해 계획과 달라진 곳: <ins>붉은 글씨</ins>는 새로 넣은 내용, <del>줄 그은 글씨</del>는 빼는 내용입니다.</p>

    <h3 class="sub" id="x-p1">1. 원기 112년 출가교화단 운영계획(안)</h3>
    <div class="plan-body" id="p1">
{plan1}
    </div>

    <h3 class="sub" id="x-p2">2. 원기 112년 정단회 운영계획(안)</h3>
    <div class="plan-body" id="p2">
{plan2}
    </div>
    <div class="h5">나. 순회 정단회 운영</div>
    {table(['일시', '교 구'], [('4월 6~7일(화,수)', '제주교구 제주국제마음센터')])}
    <div class="h5">다. 항단상황보고</div>
    {half_table(['월', '항 단'], HANG)}
    <div class="h5">라. 공부담 순서</div>
    {half_table(['월', '공부담(발표)'], GBD)}
    <p class="note2">※ 공부담 발표 단원님은 매달 정단회 일주일 전까지 원고를 수위단회사무처(<a href="mailto:wonhead@won.or.kr">wonhead@won.or.kr</a>) 혹은 최광식 교무에게 보내주시기 바랍니다.</p>
    <div class="h5">마. 정단회 일정</div>
    {sched_html}
    <div class="h5">바. 정단회비</div>
    <div class="box">
      <p><b>1) 단비 금액</b><br>- 매월 단장 40만원, 단원 5만원</p>
      <p><b>2) 단비 사용 내역</b><br>- 항단훈련단회, 순회 정단회 운영비<br>- 국내외 교구 및 교당 지원비<br>- 기타(봉불 등)</p>
    </div>

    <h3 class="sub" id="x-p3">3. 원기 112년도 출가교화단보 발행계획(안)</h3>
    <p class="note2" style="margin-top:0">※ 교리강론 및 교화대불공 월별 담당 항단을 숙지하시고, 원고제출과 섭외에 협조 부탁드립니다.</p>
    <div class="box">
      <h4>종법사 법문</h4><p>종법사 법문 : 출가교화단원들을 위한 종법사 법문</p>
      <h4>교리강론</h4>
      {half_table(['월', '주제', '작성자'], GYORI)}
      <h4>정기일기</h4><p>출가교화단 단원중에서 1~2편을 선정</p>
      <h4>교화대불공 <small style="font-weight:400;color:var(--sub)">(비고: 각단원들의 교화·공부 이야기)</small></h4>
      <p>매월 항단 담당순서에 의거해서 진행한다.</p>
      {tiles(DBG)}
      <h4>공지사항</h4><p>수위단회 결의사항, 원의회 결의사항, 출가교화단 의견제출·법의문답 건, 기타 공지사항</p>
    </div>
  </section>

  <section id="s5">
    <h2 class="sec">Ⅴ. 기 타</h2>
    <h3 class="sub" id="x-e1">1. 원기112년 항단훈련단회 시행 일정 안내</h3>
    <div class="box">
      <ul class="steps">
        <li>① 항단훈련단회는 3년차 훈련으로, 원기112년에 항단별로 일정을 조율하여 개최합니다. (차기 정·항단 합동훈련은 단 편성이 이루어지는 원기113년에 시행될 예정입니다.)</li>
        <li>② 항단훈련단회는 항단장님 주관으로 출가교화단 회순에 따라 진행하며, 수위단 중앙께서 함께하시어 종법사님의 경륜과 출가교화단 운영 방향을 전달하실 예정입니다. 아울러 항단 운영 현황과 각단 지도·관리 상황을 점검하고, 공부·교화·친애·창의를 중심으로 항단 및 각단의 실천 사례와 공부담을 나누는 자리로 마련하고자 합니다.</li>
        <li>③ 수위단회사무처에서는 원기112년 항단훈련단회 일정 가안을 아래와 같이 마련하였습니다.</li>
      </ul>
      <figure class="fig"><img src="hd-cal-1203.jpg" alt="원기112년 항단훈련단회 일정(안) 달력 (5월 22일~7월 14일)과 일정 수립 기준"><figcaption>그림을 누르면 크게 볼 수 있습니다.</figcaption></figure>
      <h4>항단별 일정(안) (날짜순) <small style="font-weight:400;color:var(--sub)">5월 22일 ~ 7월 8일 · 16회</small></h4>
      {table(['날짜', '항단', '지역', '시간', '순회'], hd_rows, cls='tb hdt')}
      <p class="note2">※ 6월 13일(일)~7월 3일(토)은 종법사님 해외 일정 기간입니다. 7월 9일 종합보고자료를 작성하여 7월 14일 정단회에서 결과를 보고합니다. 순회는 원기110년과 교차하여 중앙님 8개 항단, 상임중앙님 8개 항단으로 나누었습니다. 항단별 장소와 시간은 2월까지 조정 기간을 거쳐 정합니다.</p>
      <ul class="steps" style="margin-top:12px">
        <li>④ 항단장님께서는 가안 일정에 개최가 가능하신지 살펴보시고, 개최가 어렵거나 조정이 필요하실 경우 희망 일정을 <b>1월 6일까지</b> 수위단회사무처로 알려주시기 바랍니다. 보내주신 의견을 종합하여 항단별 일정을 조정하겠습니다.</li>
        <li>⑤ 조정된 일정과 운영계획은 정단회(1~2월)에 보고한 뒤 다시 안내드리겠습니다. 훈련단회 회순과 기초자료는 수위단회사무처에서 준비하여 사전에 공유드리겠습니다.</li>
      </ul>
    </div>

    <h3 class="sub" id="x-e2">2. 출가교화단 신분검사 페이지 개편</h3>
    <div class="box">
      <p>원기 111년 신분검사 시행에 맞추어 정보전산실과 협력하여 온라인 신분검사 페이지를 개편하였습니다. 안내는 가까이, 해설은 항목 곁에 두어 단원 각자가 조항의 뜻을 살피며 점검할 수 있도록 하는 데 뜻을 두었습니다.</p>
      <figure class="fig"><img src="sb-page.jpg" alt="온라인 신분검사 페이지 변경 사항 (안내 페이지 연결, 종별 해설, 수지대조 신설, 자기평가 신설)"><figcaption>그림을 누르면 크게 볼 수 있습니다.</figcaption></figure>
      <h4>1. 개편 주요 내용</h4>
      <p><b>1) 안내 페이지 연결</b><br>- 작성 화면 왼쪽 위 '안내' 링크와 「등록하기」 아래 '안내보기' 버튼을 추가함.</p>
      <p><b>2) 당연등급·부당등급 종별 해설</b><br>- 종별 이름 아래에 뜻풀이 해설을 추가하고, 「설명」 버튼으로 펼치고 접을 수 있도록 함.</p>
      <p><b>3) 수지대조(빈부결산) 신설</b><br>- 혜수·혜시·수입·지출·대부·차용 6항목별 해설을 붙이고, 대·차 합계를 빈·부로 자동 표시함.</p>
      <p><b>4) 자기평가 신설</b><br>- 당연등급·부당등급·혜시·혜수·종합평가 5칸에 자유롭게 적고, 다음 해 공부 계획을 세우도록 함.</p>
      <h4>2. 이용 방법</h4>
      <p>- 원티스 「출가교역자광장 – 출가교화단 – 신분검사」에서 작성<br>- 점검표 수기 작성과 온라인 작성 가운데 편한 방식을 선택하여 실시</p>
    </div>

    <h3 class="sub" id="x-e3">3. 원기 112년 정단회 회화 주제 의견 수렴 안내</h3>
    <div class="box topicbox">
      <p>정단회에서 정단원들과 자유롭게 회화하고, 함께 고민하며 혜두를 단련할 회화 주제를 선정하고자 합니다.</p>
      <p>이에 평소 의문이 들었던 내용, 교화에 대한 고민, 교리에 대한 해석, 혹은 정단회에서 함께 나누고 싶은 주제를 자유롭게 적어주시기 바랍니다.</p>
      <p>정단원님들께서 적어주신 의견은 사무처에서 취합하여, 원기 112년 정단회 회화 주제 및 운영 방향 설정의 기초자료로 삼겠습니다.</p>
      <p><b>제출기한: 12월 31일(목)</b></p>
      {table(['대 주 제', '세 부 내 용(예시)'], TOPIC)}
      <aside class="sendside"><div class="sendin">
        <div class="sst">원기 112년 정단회 회화 주제 제출하기</div>
        <button type="button" class="sbtn copy" id="copyTopic"><span class="ic">📋</span><span><b>① 양식 복사하기</b><small>대화창에 붙여 빈칸만 채우시면 됩니다</small></span></button>
        <pre class="form" id="topicText">[원기112년 정단회 회화 주제 의견] 법명:
■ 대주제(공부·교화·친애·교단현황·기타):
■ 나누고 싶은 주제:
■ 제안 배경(선택):</pre>
        <a class="sbtn kakao" href="https://open.kakao.com/o/sZ8TUMZi" target="_blank" rel="noopener"><span class="ic">💬</span><span><b>② 카톡으로 보내기</b><small>'정단회 자료 접수' 대화방에 붙여 보내기</small></span></a>
      </div></aside>
    </div>

    <h3 class="sub" id="x-e4">4. 정단회비 회계 내역 보고</h3>
    {ACC}

    <h3 class="sub" id="x-e5">5. 원기 112년 1월 정단회 안내</h3>
    <div class="box">
      <dl class="kv">
        <dt>가. 일시</dt><dd>1월 13일(수) 오전 9시</dd>
        <dt>나. 장소</dt><dd>수위단회 회의실</dd>
        <dt>다. 준비물</dt><dd>교복, 법락, 절부</dd>
        <dt>라. 항단원 상황보고</dt><dd>이항1단, 이항2단, 곤항1단, 곤항2단</dd>
        <dt>마. 공부담 발표</dt><dd>이형덕, 양제우, 이귀인, 강덕제</dd>
        <dt>바. 단비 입금 계좌</dt><dd>신협 131-020-012084 (재)원불교<br>(단장: 40만원, 중앙과 단원: 5만원)</dd>
      </dl>
    </div>
  </section>

{fb}
  <footer>원불교 수위단회사무처</footer>
</div>

<div id="opbar" aria-label="의견제출 펼치기 도구" hidden>
  <span class="ob-t">의견제출 7건</span>
  <button type="button" data-all="open">전체 펼치기</button>
  <button type="button" data-all="close">전체 닫기</button>
</div>
<div id="lb" aria-hidden="true"><img alt=""></div>
<script>{js}
  /* 목차·목록에서 펼침 항목으로 갈 때 자동으로 펼치기 */
  document.querySelectorAll('[data-open]').forEach(a=>a.addEventListener('click',()=>{{const d=document.getElementById(a.dataset.open);if(d)d.open=true;}}));
  if(location.hash){{const d=document.querySelector(location.hash);if(d&&d.tagName==='DETAILS')d.open=true;}}
  /* 의견제출 구역에서만 보이는 전체 펼치기/닫기 */
  const ob=document.getElementById('opbar'), ops=[...document.querySelectorAll('details.op')];
  const s3=document.getElementById('s3');
  new IntersectionObserver(es=>es.forEach(e=>{{ob.hidden=!e.isIntersecting;}}),{{rootMargin:'-30% 0px -30% 0px'}}).observe(s3);
  ob.querySelector('[data-all="open"]').addEventListener('click',()=>ops.forEach(d=>d.open=true));
  ob.querySelector('[data-all="close"]').addEventListener('click',()=>{{ops.forEach(d=>d.open=false);document.getElementById('x-op2').scrollIntoView({{behavior:'smooth'}});}});
  /* 그림 크게 보기 */
  const lb=document.getElementById('lb');
  document.querySelectorAll('.fig img').forEach(i=>i.addEventListener('click',()=>{{lb.querySelector('img').src=i.src;lb.classList.add('on');}}));
  lb.addEventListener('click',()=>lb.classList.remove('on'));
</script>
<script>
(()=>{{const b=document.getElementById('copyTopic'),t=document.getElementById('topicText');if(!b||!t)return;
const lab=b.querySelector('b'),org=lab.textContent;
function ok(){{b.classList.add('done');lab.textContent='복사되었습니다';setTimeout(()=>{{b.classList.remove('done');lab.textContent=org;}},2200);}}
b.addEventListener('click',()=>{{const s=t.textContent;
if(navigator.clipboard&&window.isSecureContext){{navigator.clipboard.writeText(s).then(ok,fallback);}}else fallback();
function fallback(){{const a=document.createElement('textarea');a.value=s;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{{document.execCommand('copy');ok();}}catch(e){{}}a.remove();}}}});}})();
</script>
</body>
</html>
'''

# 줄 그은 문장 앞 번호 '2)'는 원본처럼 줄을 긋지 않는다
page = page.replace('</body>', open(T('jeolbu_motion.html'), encoding='utf-8').read() + '\n</body>', 1)
page = page.replace('<del>2) ', '2) <del>')
# 피드백 폼: 12월 페이지로 구분
page = page.replace("const PAGE = '원기111년 11월 정단회 자료집';", "const PAGE = '원기111년 12월 정단회 자료집';")
page = page.replace("const KEY = 'fb-jaryojip-111-11';", "const KEY = 'fb-jaryojip-111-12';")
page = page.replace('이번 달 자료집은 처음으로 웹페이지로 준비해 보았습니다.', '지난달에 이어 이번 달 자료집도 웹페이지로 준비했습니다.')
assert "'원기111년 12월 정단회 자료집'" in page and 'fb-jaryojip-111-12' in page and '지난달에 이어' in page

open(os.path.join(repo, 'jaryojip', 'index.html'), 'w', encoding='utf-8').write(page)
print('ok', len(page))
