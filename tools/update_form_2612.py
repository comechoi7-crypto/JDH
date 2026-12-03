"""접수 안내(/)·상황보고(/report/)의 '담아 주실 내용' 목록과 복사용 양식을 새 틀로 바꾼다.

새 틀: 단회 운영과 공부 → 지도·살핌 → 공동교화 → 교당·기관 특항 → 훈련·기도·봉공 → 단원 소식
사용: python3 -I tools/update_form_2612.py <저장소 경로>
"""
import os, re, sys

TOPICS = '''    <ul class="topics">
      <li><b>단회 운영과 공부</b><span>항단회·각단회 개최, 회화 주제, 상시일기 점검과 문답·감정·해오</span></li>
      <li><b>지도·살핌</b><span>각단장과 단원을 살피고 이끈 일, 도움이 필요한 부분</span></li>
      <li><b>함께하는 공동교화</b><span>각단·지역이 함께한 훈련, 합동법회, 천도재 등</span></li>
      <li><b>교당·기관 특항</b><span>교당과 기관의 행사, 새 프로그램, 지역사회 활동</span></li>
      <li><b>훈련·기도·봉공</b><span>교구·지구 훈련, 성지순례, 기도식, 나눔과 지역 연대</span></li>
      <li><b>단원 소식</b><span>단원들의 근황과 경조사</span></li>
    </ul>'''

FORM = '''<pre class="form" id="formText">[12월 정단회 상황보고] ○항 ○단 (보고: ○○○)

■ 단회 운영과 공부
 (항단회·각단회, 회화 주제, 상시일기 점검, 문답·감정·해오)

■ 지도·살핌
 (각단장·단원을 살핀 일, 도움이 필요한 부분)

■ 공동교화·교당/기관 특항

■ 훈련·기도·봉공

■ 단원 소식</pre>'''

for rel in ('index.html', os.path.join('report', 'index.html')):
    p = os.path.join(sys.argv[1], rel)
    s = open(p, encoding='utf-8').read()
    s, n1 = re.subn(r'    <ul class="topics">.*?</ul>', TOPICS, s, count=1, flags=re.S)
    s, n2 = re.subn(r'<pre class="form" id="formText">.*?</pre>', FORM, s, count=1, flags=re.S)
    assert n1 == 1 and n2 == 1, rel
    open(p, 'w', encoding='utf-8').write(s)
    print('ok', rel)
