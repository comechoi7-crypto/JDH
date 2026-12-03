"""접수 안내(/)·상황보고(/report/)의 '보내주시는 방법'에 카톡 오픈채팅 버튼과 양식 복사 버튼을 넣는다.

사용: python3 -I tools/add_send_buttons_2612.py <저장소 경로>
오픈채팅: '정단회 자료 접수' 1:1 오픈채팅방
"""
import os, sys

KAKAO = 'https://open.kakao.com/o/sZ8TUMZi'
MONTH = '12월'
OLD = '<p>한글·워드·PDF 파일이나 카카오톡 메시지 등 편하신 방식으로 보내주시면 됩니다. 사진도 함께 보내주시면 정단회 자료에 담아 함께 나누겠습니다.</p>\n  </section>'
NEW = f'''<p><b>① 양식 복사하기</b>로 양식을 복사하신 뒤 <b>② 카톡으로 보내기</b>를 누르시면 수위단회사무처 '정단회 자료 접수' 대화방이 열립니다. 양식을 붙여 빈칸을 채워 보내주시고, 한글·워드·PDF 파일이나 사진도 그곳으로 보내주시면 정단회 자료에 담아 함께 나누겠습니다.</p>
    <div class="send">
      <a class="sbtn kakao" href="{KAKAO}" target="_blank" rel="noopener"><span class="ic">💬</span><span><b>카톡으로 보내기</b><small>'정단회 자료 접수' 대화방 열기</small></span></a>
      <button type="button" class="sbtn copy" id="copyForm"><span class="ic">📋</span><span><b>양식 복사하기</b><small>대화창에 붙여 빈칸만 채우시면 됩니다</small></span></button>
    </div>
    <pre class="form" id="formText">[{MONTH} 정단회 상황보고] ○항 ○단
■ 공동교화·교당/기관 특항:
■ 훈련·기도·봉공:
■ 문답·감정·해오:
■ 단원 소식:</pre>
    <p class="note">따로 실을 내용이 없으시면 "특이사항 없음, 구두 보고"처럼 짧게 보내주셔도 됩니다.</p>
  </section>'''
CSS = '''  .send{display:grid;gap:8px;margin:14px 0 10px}
  .sbtn{display:flex;align-items:center;gap:12px;width:100%;text-align:left;font:inherit;border:0;border-radius:12px;padding:14px 16px;cursor:pointer;text-decoration:none}
  .sbtn .ic{font-size:22px;line-height:1}
  .sbtn b{display:block;font-size:16px}
  .sbtn small{display:block;font-size:13px;opacity:.8;margin-top:1px}
  .sbtn.kakao{background:#fee500;color:#191919}
  .sbtn.copy{background:var(--card);color:var(--ink);border:1px solid var(--line)}
  .sbtn.copy.done{background:#e3f2ea;border-color:#e3f2ea;color:#2f6b49}
  pre.form{white-space:pre-wrap;font:inherit;font-size:14px;background:var(--card);border:1px dashed #c9ced4;border-radius:10px;padding:12px 14px;margin:0 0 8px;color:var(--sub)}
'''
JS = '''<script>
(()=>{const b=document.getElementById('copyForm'),t=document.getElementById('formText');if(!b||!t)return;
const lab=b.querySelector('b'),org=lab.textContent;
function ok(){b.classList.add('done');lab.textContent='복사되었습니다';setTimeout(()=>{b.classList.remove('done');lab.textContent=org;},2200);}
b.addEventListener('click',()=>{const s=t.textContent;
if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(s).then(ok,fallback);}else fallback();
function fallback(){const a=document.createElement('textarea');a.value=s;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{document.execCommand('copy');ok();}catch(e){}a.remove();}});})();
</script>
</body>'''

for rel in ('index.html', os.path.join('report', 'index.html')):
    p = os.path.join(sys.argv[1], rel)
    s = open(p, encoding='utf-8').read()
    if 'id="copyForm"' in s:
        print('skip', rel); continue
    assert s.count(OLD) == 1, rel
    s = s.replace(OLD, NEW, 1)
    s = s.replace('</style>', CSS + '</style>', 1)
    assert s.count('</body>') == 1
    s = s.replace('</body>', JS, 1)
    open(p, 'w', encoding='utf-8').write(s)
    print('ok', rel)
