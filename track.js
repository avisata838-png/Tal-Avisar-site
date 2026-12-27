// Measures how visitors use the site, in Google Analytics 4 (free, no paid tools).
// - Videos: video_start, video_progress (25/50/75%), video_complete, with the video's name (video_title).
// - Scrolling: scroll at 25/50/75% (Google already sends 90% by itself), in percent_scrolled.
// - Clicks: cta_click on every link and button, with its text and where on the page it sits (link_text).
// All parameter names are ones GA4 already shows in its reports, so nothing has to be set up in GA4.
// The lead counting (generate_lead) in the page head stays as it is.
(function(){
  if(typeof window.gtag!=='function')return;
  function send(name,params){try{window.gtag('event',name,params);}catch(e){}}
  function clean(t,max){return (t||'').replace(/\s+/g,' ').trim().slice(0,max||100);}

  // ---------- Videos ----------
  var NAMES={
    '360-v18.mp4':'סרטון ראשי 360 (מתנגן לבד בלי קול)',
    '360-v17.mp4':'סרטון ראשי 360 (מתנגן לבד בלי קול)',
    '360-v11.mp4':'סרטון ראשי 360 (מתנגן לבד בלי קול)',
    'why.mp4':'למה לבחור בי כמתווך',
    'why-v2.mp4':'למה לקחת מתווך (גרסה חדשה)',
    'clients.mp4':'לקוחות ממליצים',
    'clients-v3.mp4':'לקוחות ממליצים (גרסה חדשה)',
    'clients-v2.mp4':'לקוחות ממליצים (גרסה חדשה)',
    'v4.mp4':'סרטון בגלריית שלטי החוצות'
  };
  function fileOf(v){var s=v.currentSrc||v.getAttribute('src')||'';var q=v.querySelector('source');if(!s&&q)s=q.getAttribute('src')||'';return s.split('?')[0].split('/').pop();}
  function titleOf(v){
    if(v.getAttribute('data-name'))return clean(v.getAttribute('data-name'));
    if(v.__label)return v.__label;
    var f=fileOf(v);if(NAMES[f])return NAMES[f];
    var fig=v.closest&&v.closest('figure'),cap=fig&&fig.querySelector('figcaption');
    if(cap){var c=cap.cloneNode(true),s=c.querySelectorAll('span');for(var i=0;i<s.length;i++)s[i].remove();var t=clean(c.textContent);if(t)return t;}
    return clean(v.getAttribute('aria-label'))||f||'סרטון';
  }
  function watch(v){
    if(v.__tracked)return;v.__tracked=true;
    var started=false,done={},completed=false;
    function base(){return {video_title:titleOf(v),video_url:fileOf(v),video_provider:'האתר',video_duration:Math.round(v.duration||0),video_current_time:Math.round(v.currentTime||0)};}
    v.addEventListener('play',function(){
      if(started)return;started=true;var p=base();p.video_percent=0;send('video_start',p);
    });
    v.addEventListener('timeupdate',function(){
      if(!started||!v.duration||!isFinite(v.duration))return;
      var pct=v.currentTime/v.duration*100;
      [25,50,75].forEach(function(m){if(pct>=m&&!done[m]){done[m]=true;var p=base();p.video_percent=m;send('video_progress',p);}});
      // A looping video never sends "ended", so count it as watched at 97%.
      if(pct>=97&&!completed){completed=true;var p=base();p.video_percent=100;send('video_complete',p);}
    });
    // A silent video that the visitor turns the sound on for counts as a new, real viewing.
    v.addEventListener('volumechange',function(){
      if(v.muted||v.__sound)return;v.__sound=true;
      if(/^360-/.test(fileOf(v)))v.__label='סרטון ראשי 360 (צפייה עם קול)';else v.__label=titleOf(v)+' (עם קול)';
      started=true;done={};completed=false;var p=base();p.video_percent=0;send('video_start',p);
    });
    v.addEventListener('ended',function(){if(!completed){completed=true;var p=base();p.video_percent=100;send('video_complete',p);}});
  }
  function watchAll(){var vs=document.querySelectorAll('video');for(var i=0;i<vs.length;i++)watch(vs[i]);}

  // ---------- Scrolling ----------
  var marks={};
  function onScroll(){
    var d=document.documentElement,b=document.body;
    var h=Math.max(d.scrollHeight,b?b.scrollHeight:0)-window.innerHeight;if(h<=0)return;
    var pct=(window.pageYOffset||d.scrollTop)/h*100;
    [25,50,75].forEach(function(m){if(pct>=m&&!marks[m]){marks[m]=true;send('scroll',{percent_scrolled:m});}});
  }

  // ---------- Clicks on links and buttons ----------
  function areaOf(el){
    var a=el.closest('section,header,footer,nav,form,figure');
    while(a){
      var n=a.getAttribute('aria-label');if(n)return clean(n,40);
      var t=a.tagName.toLowerCase();
      if(t==='header')return 'כותרת עליונה';
      if(t==='footer')return 'תחתית העמוד';
      if(t==='form')return 'טופס יצירת קשר';
      var h=a.querySelector('h1,h2');if(h&&t==='section')return clean(h.textContent,40);
      if(a.id)return a.id;
      a=a.parentElement&&a.parentElement.closest('section,header,footer,nav,form');
    }
    return 'עמוד';
  }
  document.addEventListener('click',function(e){
    var el=e.target.closest&&e.target.closest('a[href],button,summary');if(!el)return;
    var text=clean(el.textContent||el.getAttribute('aria-label')||el.getAttribute('title'),60)||clean(el.getAttribute('aria-label'),60)||'(ללא טקסט)';
    // The main video's sound button changes its own text, so name it by what the click does.
    if(el.id==='hvs'){var hv=document.getElementById('hv');text=hv&&hv.muted?'הפעלת קול בסרטון הראשי':'השתקת הסרטון הראשי';}
    var href=el.getAttribute('href')||'';
    send('cta_click',{link_text:text+' · '+areaOf(el),link_url:href?clean(href.split('?')[0],100):'(כפתור)',link_classes:clean(el.className,60)});
  },true);

  function start(){watchAll();window.addEventListener('scroll',onScroll,{passive:true});onScroll();}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
