  /* ── 왼쪽 목차: 본문 '목 차'를 그대로 옮겨 만들고, 읽는 위치를 따라 표시 ── */
  (function(){
    const src=document.querySelector('.mokcha'); if(!src) return;
    const side=document.createElement('aside'); side.id='side'; side.setAttribute('aria-label','목차');
    let h='<div class="st">목 차</div><a class="lone" href="#order">회 순</a>';
    src.querySelectorAll('.mg').forEach(g=>{
      const [head,...rest]=g.querySelectorAll('a');
      h+='<div class="g"><a class="mh" href="'+head.getAttribute('href')+'">'+head.innerHTML+'</a><div class="subs">'+rest.map(a=>a.outerHTML).join('')+'</div></div>';
    });
    if(document.getElementById('fb')) h+='<a class="lone" href="#fb">의견 남기기</a>';
    side.innerHTML=h;
    const btn=document.createElement('button'); btn.id='side-btn'; btn.type='button'; btn.innerHTML='☰ 목차';
    const dim=document.createElement('div'); dim.id='side-dim';
    document.body.append(side,dim,btn);
    const close=()=>document.body.classList.remove('side-on');
    btn.addEventListener('click',()=>document.body.classList.add('side-on'));
    dim.addEventListener('click',close);
    side.addEventListener('click',e=>{ if(e.target.closest('a')) close(); });

    /* 읽는 위치 표시 */
    const links=[...side.querySelectorAll('a[href^="#"]')];
    const targets=links.map(a=>document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
    const uniq=[...new Set(targets)];
    function spy(){
      const y=window.innerHeight*0.25; let cur=null;
      uniq.forEach(t=>{ if(t.getBoundingClientRect().top<=y) cur=t; });
      links.forEach(a=>a.classList.toggle('on',!!cur&&a.getAttribute('href')==='#'+cur.id));
      const sec=cur&&(cur.closest('section')||cur);
      side.querySelectorAll('.g').forEach(g=>{
        const hid=g.querySelector('.mh').getAttribute('href').slice(1);
        const on=!!sec&&sec.id===hid;
        g.classList.toggle('open',on);
        g.querySelector('.mh').classList.toggle('on',on&&cur===sec);
      });
    }
    let tk=false;
    window.addEventListener('scroll',()=>{ if(!tk){tk=true;requestAnimationFrame(()=>{spy();tk=false;});} },{passive:true});
    window.addEventListener('resize',spy); spy();
  })();
