"""양식(pre)을 '① 양식 복사하기' 바로 아래, '② 카톡으로 보내기' 위로 옮긴다.
사용: python3 -I tools/form_under_copy_2612.py <저장소 경로>"""
import os, re, sys
for rel in ('index.html', 'report/index.html', 'tools/build_jaryojip_2612.py'):
    p = os.path.join(sys.argv[1], rel)
    s = open(p, encoding='utf-8').read()
    m = re.search(r'([ \t]*<a class="sbtn kakao"[^\n]*\n)((?:[ \t]*</div>\n)?)([ \t]*<pre class="form"[^\n]*\n(?:.*?\n)*?.*?</pre>\n)', s)
    if not m:
        print('skip', rel); continue
    kakao, close, pre = m.groups()
    ind = re.match(r'[ \t]*', kakao).group(0)
    pre = ind + pre.lstrip(' \t')
    s = s[:m.start()] + pre + kakao + close + s[m.end():]
    open(p, 'w', encoding='utf-8').write(s)
    print('ok', rel)
