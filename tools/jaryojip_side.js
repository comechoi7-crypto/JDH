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

    /* 목차 항목을 한 줄로: 넘치면 글자 크기·자간을 조금씩 줄여 맞춤 (최소 10.5px, 그래도 넘치면 … 처리) */
    function fit(){
      side.querySelectorAll('a').forEach(a=>{
        a.style.fontSize=''; a.style.letterSpacing='';
        /* 보통 글씨와 굵은 글씨(읽는 위치 표시) 둘 다 한 줄에 들어가도록 맞춤 */
        const over=()=>{ a.style.fontWeight='700'; const b=a.scrollWidth>a.clientWidth; a.style.fontWeight=''; return b||a.scrollWidth>a.clientWidth; };
        let fs=parseFloat(getComputedStyle(a).fontSize), ls=-0.02;
        while(over() && (fs>10.5 || ls>-0.055)){
          if(ls>-0.055) ls-=0.01; else fs-=0.5;
          a.style.letterSpacing=ls.toFixed(2)+'em'; a.style.fontSize=fs+'px';
        }
        a.title=a.scrollWidth>a.clientWidth ? a.textContent.trim() : '';
      });
    }
    let ft; window.addEventListener('resize',()=>{clearTimeout(ft);ft=setTimeout(fit,120);});
    btn.addEventListener('click',()=>requestAnimationFrame(fit));
    fit(); if(document.fonts){ document.fonts.ready.then(fit); document.fonts.addEventListener('loadingdone',fit); }
    window.addEventListener('load',fit); setTimeout(fit,1500);
  })();
