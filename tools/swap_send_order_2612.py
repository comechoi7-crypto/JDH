"""'양식 복사하기'를 ① 먼저, '카톡으로 보내기'를 ② 다음으로 바꾼다(자료집·접수 안내·상황보고).
사용: python3 -I tools/swap_send_order_2612.py <저장소 경로>"""
import os, re, sys
for rel in ('index.html', 'report/index.html', 'tools/build_jaryojip_2612.py'):
    p = os.path.join(sys.argv[1], rel)
    s = open(p, encoding='utf-8').read()
    pat = re.compile(r'([ \t]*<a class="sbtn kakao"[^\n]*\n)([ \t]*<button type="button" class="sbtn copy"[^\n]*\n)')
    m = pat.search(s)
    if not m:
        print('skip', rel); continue
    kakao, copy = m.group(1), m.group(2)
    copy = copy.replace('<b>양식 복사하기</b>', '<b>① 양식 복사하기</b>')
    kakao = kakao.replace('<b>카톡으로 보내기</b>', '<b>② 카톡으로 보내기</b>')
    kakao = re.sub(r"<small>'정단회 자료 접수' 대화방 열기</small>", "<small>'정단회 자료 접수' 대화방에 붙여 보내기</small>", kakao)
    s = s[:m.start()] + copy + kakao + s[m.end():]
    open(p, 'w', encoding='utf-8').write(s)
    print('ok', rel)
