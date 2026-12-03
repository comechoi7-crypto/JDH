"""12월 상황보고 페이지(/report/) 맨 아래에 '자료집으로 돌아가기' 버튼을 넣는다(이미 있으면 건너뜀).
사용: python3 -I tools/report_add_back_2612.py <저장소 경로>"""
import os, sys
p = os.path.join(sys.argv[1], 'report', 'index.html')
s = open(p, encoding='utf-8').read()
if '자료집으로 돌아가기' not in s:
    s = s.replace('  <footer>', '  <a class="linkcard" href="../jaryojip/?v=2612#s2"><div><b>자료집으로 돌아가기</b>'
                  '<span>Ⅱ. 문답·감정·해오로 이동</span></div><span class="arr">›</span></a>\n\n  <footer>', 1)
    open(p, 'w', encoding='utf-8').write(s)
