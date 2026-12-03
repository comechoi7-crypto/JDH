
  const tabs=[...document.querySelectorAll('[role="tab"]')];
  tabs.forEach(t=>t.addEventListener('click',()=>{
    tabs.forEach(b=>{const on=b===t;b.setAttribute('aria-selected',on);document.getElementById(b.getAttribute('aria-controls')).hidden=!on;});
  }));
  function openTab(id){tabs.forEach(b=>{const on=b.getAttribute('aria-controls')===id;b.setAttribute('aria-selected',on);document.getElementById(b.getAttribute('aria-controls')).hidden=!on;});}
  document.querySelectorAll('.nm').forEach(n=>n.addEventListener('click',ev=>{ev.preventDefault();openTab(n.dataset.t);document.getElementById('x-gb').scrollIntoView({behavior:'smooth'});}));
  const goTop=()=>document.getElementById('x-gb').scrollIntoView({behavior:'smooth'});
  document.querySelectorAll('[data-go]').forEach(b=>b.addEventListener('click',()=>{openTab(b.dataset.go);goTop();}));
  document.querySelectorAll('[data-top]').forEach(b=>b.addEventListener('click',goTop));

  /* ── 피드백: 결과는 구글 시트로만 전송 ── */
  (function(){
    const ENDPOINT = 'https://script.google.com/macros/s/AKfycbx05-jVbDUltWsWmVOqYlw50ftcxXVhAvNOp27dnqiKDsfq9pSj5F_r7gPbGnSyfV9h/exec';
    const PAGE = '원기111년 11월 정단회 자료집';
    const KEY = 'fb-jaryojip-111-11';
    const form = document.getElementById('fb-form'), done = document.getElementById('fb-done'), msg = document.getElementById('fb-msg');
    const btn = form.querySelector('button[type=submit]');
    const showDone = on => { form.hidden = on; done.hidden = !on; };
    try { if (localStorage.getItem(KEY)) showDone(true); } catch(e) {}
    document.getElementById('fb-again').addEventListener('click', () => { form.reset(); msg.textContent=''; showDone(false); });
    form.addEventListener('submit', async ev => {
      ev.preventDefault();
      const score = (form.querySelector('input[name=score]:checked')||{}).value;
      if (!score) { msg.textContent = '만족도를 먼저 골라 주세요.'; return; }
      if (form.website.value) return;
      btn.disabled = true; msg.textContent = '보내는 중입니다…';
      const body = new URLSearchParams({ page: PAGE, score, comment: form.comment.value.trim(), device: /Mobi/i.test(navigator.userAgent) ? '모바일' : 'PC' });
      try {
        await fetch(ENDPOINT, { method: 'POST', mode: 'no-cors', body });
        try { localStorage.setItem(KEY, '1'); } catch(e) {}
        showDone(true);
      } catch(e) {
        msg.textContent = '전송하지 못했습니다. 인터넷 연결을 확인한 뒤 다시 눌러 주세요.';
      } finally { btn.disabled = false; }
    });
  })();
