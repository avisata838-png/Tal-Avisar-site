(function(){
  // Sends the contact form to Tal's sheet, tells the visitor what happened, and counts the lead only then.
  var URL_='https://docs.google.com/forms/d/e/1FAIpQLScRyXW500G_6GjJDhBwVTP3kiYHvWU3eXidZYCEzr905GJTrA/formResponse';
  var f=document.getElementById('f');if(!f)return;
  // Which ad or link brought the visitor, kept for this visit only.
  var src='';
  try{
    var q=new URLSearchParams(location.search),got=['utm_source','utm_medium','utm_campaign','utm_content','utm_term'].map(function(k){return q.get(k);}).filter(Boolean).join(' / ');
    if(!got)got=q.get('gclid')?'google ads':q.get('fbclid')?'facebook':'';
    if(!got&&document.referrer&&document.referrer.indexOf(location.host)<0)got=new URL(document.referrer).hostname;
    if(got)sessionStorage.setItem('avisar_src',got.slice(0,150));
    src=sessionStorage.getItem('avisar_src')||'';
  }catch(e){}
  function v(id){var e=document.getElementById(id);return e?e.value.trim():'';}
  var msg=document.getElementById('msg'),btn=f.querySelector('button[type=submit]'),busy=false;
  f.addEventListener('submit',function(e){
    e.preventDefault();if(busy)return;
    var phone=v('p').replace(/[^0-9+]/g,'');
    if(!/^(0\d{8,9}|\+\d{9,14}|972\d{8,9})$/.test(phone)){msg.textContent='נראה שחסרה ספרה בטלפון. בדקו אותו ונסו שוב.';document.getElementById('p').focus();return;}
    busy=true;btn.disabled=true;msg.textContent='שולח…';
    var want=v('k')||'הערכת שווי';
    var type=/הערכת שווי|למכור|להשכיר/.test(want)?'seller':/לקנות|לשכור/.test(want)?'buyer':'general';
    var body=new URLSearchParams({'entry.1071591761':v('n'),'entry.242102257':v('p'),'entry.1426262611':['מעניין: '+want,'נכס: '+v('a'),'עמוד: '+location.pathname,'מקור: '+(src||'ישיר')].join(' | ')});
    var ctl=window.AbortController?new AbortController():null,t=setTimeout(function(){if(ctl)ctl.abort();},12000);
    var send=v('hp')?Promise.resolve():fetch(URL_,{method:'POST',mode:'no-cors',body:body,signal:ctl?ctl.signal:undefined});
    send.then(function(){
      clearTimeout(t);
      if(!v('hp')&&window.avisarLead)window.avisarLead(type);
      var txt='היי טל, אני '+v('n')+' ('+v('p')+'). השארתי פרטים באתר: '+want+(v('a')?'. הנכס: '+v('a'):'');
      var d=document.createElement('div');d.className='done';d.setAttribute('role','status');d.tabIndex=-1;
      d.innerHTML='<b>תודה! עוד צעד קטן</b><p>הפרטים בדרך אליי, ואחזור אליכם אישית. כדי לוודא שהגיעו, שלחו לי אותם גם בוואטסאפ. ההודעה כבר כתובה.</p><p>לא שמעתם ממני? התקשרו: <a href="tel:+972502299882" dir="ltr">050-2299882</a></p>';
      var a=document.createElement('a');a.className='btn r';a.href='https://wa.me/972502299882?text='+encodeURIComponent(txt);a.textContent='שליחה גם בוואטסאפ';
      d.appendChild(a);f.replaceWith(d);d.focus({preventScroll:true});d.scrollIntoView({block:'center'});
    }).catch(function(){
      clearTimeout(t);busy=false;btn.disabled=false;
      msg.textContent='הפרטים לא נשלחו. נסו שוב, או התקשרו: 050-2299882';
    });
  });
})();
