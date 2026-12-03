"""12월 상황보고: 태항 1·2단을 하나로 묶어 '접수'로 바꾸고(교구장 혁산님 종합 발표), 건항 2단도 '접수'(구두 보고)로 바꾼다.

사용: python3 -I tools/report_taehang_2612.py <저장소 경로>
- /report/ : 접수 현황 두 칸 → '태항 1·2단 · 접수' 한 칸, 탭 두 개 → '태항 1·2단' 한 개
- /jaryojip/ 는 build_jaryojip_2612.py 에서 표기를 함께 바꾼다
"""
import os, sys

p = os.path.join(sys.argv[1], 'report', 'index.html')
s = open(p, encoding='utf-8').read()

reps = [
    ('    <div class="st"><b>태항 1단</b><span class="wait">접수 중</span></div>\n'
     '    <div class="st"><b>태항 2단</b><span class="wait">접수 중</span></div>\n',
     '    <div class="st"><b>태항 1·2단</b><span class="wait">미접수</span></div>\n'),
    ('      <button role="tab" aria-selected="false" aria-controls="p3" id="t3">태항 1단</button>\n'
     '      <button role="tab" aria-selected="false" aria-controls="p4" id="t4">태항 2단</button>\n',
     '      <button role="tab" aria-selected="false" aria-controls="p3" id="t3">태항 1·2단</button>\n'),
    ('''    <div class="panel" id="p3" role="tabpanel" aria-labelledby="t3" hidden>
      <div class="group">태항</div>
      <div class="pending"><b>태항 1단 상황보고</b>보내주시는 대로 이곳에 담아 함께 나누겠습니다.</div>
    </div>

    <div class="panel" id="p4" role="tabpanel" aria-labelledby="t4" hidden>
      <div class="group">태항</div>
      <div class="pending"><b>태항 2단 상황보고</b>보내주시는 대로 이곳에 담아 함께 나누겠습니다.</div>
    </div>
''',
     '''    <div class="panel" id="p3" role="tabpanel" aria-labelledby="t3" hidden>
      <div class="group">태항</div>
      <div class="pending done"><b>태항 1·2단 상황보고</b>이번 달은 특이사항이 없습니다.<br>정단회에서 교구장 혁산님께서 태항 1·2단을 종합하여 발표하실 예정입니다.</div>
    </div>
'''),
    ('  .pending b{display:block;color:var(--ink);font-size:16px;margin-bottom:4px}\n',
     '  .pending b{display:block;color:var(--ink);font-size:16px;margin-bottom:4px}\n'
     '  .pending.done{border-style:solid;border-color:var(--line);color:var(--ink);padding:32px 20px;line-height:1.8}\n'),
    ('    <div class="st"><b>건항 2단</b><span class="wait">접수 중</span></div>\n',
     '    <div class="st"><b>건항 2단</b><span class="ok">접수</span></div>\n'),
    ('''      <div class="group">건항</div>
      <div class="pending"><b>건항 2단 상황보고</b>보내주시는 대로 이곳에 담아 함께 나누겠습니다.</div>
''',
     '''      <div class="group">건항</div>
      <div class="pending done"><b>건항 2단 상황보고</b>이번 달은 따로 실을 내용이 없습니다.<br>정단회에서 구두로 보고하실 예정입니다.</div>
'''),
]
s = s.replace('grid-template-columns:repeat(4,1fr);gap:8px;margin:0}', 'grid-template-columns:repeat(3,1fr);gap:8px;margin:0}', 1)
if '태항 1·2단</b><span class="wait">미접수' not in s:
    for a, b in reps:
        assert a in s, a[:60]
        s = s.replace(a, b, 1)
    open(p, 'w', encoding='utf-8').write(s)
print('ok')
