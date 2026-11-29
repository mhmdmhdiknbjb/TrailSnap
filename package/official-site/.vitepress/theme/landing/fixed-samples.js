// Curated, fictional website samples. This module makes no network requests.
export function initFixedSamples(root) {
  const document = { getElementById: id => root.querySelector('#' + id) };
  const pages=[
    {date:'2025.10.03',short:'10 / 03',weekday:'جمعه',place:'کنار دریاچه، کلبهٔ کوهستانی',title:'قدم‌زدن کنار دریاچه',photos:['lake.jpg','mountain.jpg','forest.jpg'],moment:'forest.jpg',caption:['صبح که پنجره را باز کردیم، مه نازکی روی دریاچه بود. کوه‌ها در دوردست پیدا بودند و انعکاس کلبه روی آب مثل کارت‌پستالی نیمه‌تمام بود.','بی‌عجله کنار دریاچه راه رفتیم. باد برگ‌ها را تکان می‌داد و کسی که عکس می‌گرفت صبر کرد تا بقیه سر برگردانند.','بعد فهمیدیم عکس‌های محبوبمان همان عکس‌های بی‌هوا بودند. کوه‌هایی که با هم دیدیم، نور کنار راه و وقتی که بالاخره آهسته‌تر قدم زدیم.'],note:'پیاده‌روی کنار دریاچه / کلبهٔ کوهستانی / همسفران'},
    {date:'2025.10.04',short:'10 / 04',weekday:'شنبه',place:'کوهستان، مسیر جنگلی',title:'در سکوت جنگل',photos:['forest.jpg','lake.jpg','mountain.jpg'],moment:'mountain.jpg',caption:['وقتی وارد جنگل شدیم، گوشی فقط یک خط آنتن داشت. نور از لابه‌لای شاخه‌ها می‌تابید و روی خزه‌ها و برگ‌ها لکه‌های روشن می‌انداخت.','راه نم داشت و هوا بوی گیاهان می‌داد. گاهی کسی برای عکس گرفتن از درختی می‌ایستاد و ما همان‌جا منتظر می‌ماندیم و به آواز پرنده‌ها گوش می‌دادیم.','در راه برگشت که عکس‌ها را ورق زدیم، تازه یادمان آمد صبح چقدر راه رفته بودیم. لحظه‌های بی‌عجله در همین دفتر ماندند.'],note:'مسیر جنگلی / سایهٔ درختان / هوای کوهستان'},
    {date:'2025.10.05',short:'10 / 05',weekday:'یکشنبه',place:'ساحل، آخرین روز تعطیلات',title:'یک نگاه دیگر به دریا، بعد خانه',photos:['sea.jpg','forest.jpg','lake.jpg'],moment:'sea.jpg',caption:['روز آخر را کنار دریا گذراندیم. ساحل خلوت بود و موج‌ها یکی‌یکی می‌آمدند و رد پاها را می‌شستند.','لب ساحل نشستیم و دربارهٔ برگشتن به خانه حرف زدیم. دوربین پر از عکس بود و باز هم از ابرها و همسفرمان عکس گرفتیم.','سفر به پایان رسید و برای مرتب کردن عکس‌ها وقت هست. یک روز شلوغ دوباره به این صفحه برمی‌گردیم تا نسیم دریا را به یاد بیاوریم.'],note:'قدم‌زدن در ساحل / تماشای ابرها / برگشتن با عکس‌ها'}
  ];
  let bookPage=0;
  const book=document.getElementById('fixed-book');
  book.innerHTML='<div class="nb-spread" id="nb-spread" aria-live="polite"></div><nav class="nb-nav" aria-label="ورق زدن نمونهٔ روزنگار"><button id="nb-prev" type="button">→ صفحهٔ قبل</button><span id="nb-page"></span><button id="nb-next" type="button">صفحهٔ بعد ←</button></nav>';
  function renderBook(animate=false){
    const day=pages[bookPage];
    document.getElementById('nb-spread').innerHTML=`<section class="nb-sheet nb-photo-sheet"><div class="nb-running"><span>TrailSnap، میان کوه و دریا</span><span>${day.date}</span></div><div class="nb-date"><strong>${day.short}</strong><span>${day.weekday} · یادداشت تعطیلات</span></div><div class="nb-photos">${day.photos.map((photo,i)=>`<img src="/showcase/assets/${photo}" alt="${['دریاچه، کوه‌ها و منظرهٔ سفر','منظره‌ای در سفر','نور و سایه در سفر'][i]}" loading="eager">`).join('')}</div><div class="nb-photo-caption">${day.note}</div><span class="nb-number">${String(bookPage*2+1).padStart(2,'0')}</span></section><section class="nb-sheet nb-writing-sheet"><div class="nb-running"><span>${day.date} · داستان امروز</span><span>✧</span></div><p class="nb-kicker">روزنگار تصویری من، ${day.weekday}</p><h3>${day.title}</h3><div class="nb-prose">${day.caption.map(text=>`<p>${text}</p>`).join('')}</div><div class="nb-moment"><div><span>لحظه‌های امروز</span><strong>${day.place}</strong><small>عکس‌ها و نوشته‌ها در یک صفحه.</small></div><img src="/showcase/assets/${day.moment}" alt="لحظه‌ای به‌یادماندنی از سفر"></div><div class="nb-bottom"><span>نمونهٔ روزنگار، عکس‌ها از Unsplash</span><span class="nb-number">${String(bookPage*2+2).padStart(2,'0')}</span></div></section>`;
    document.getElementById('nb-prev').disabled=bookPage===0;
    document.getElementById('nb-next').disabled=bookPage===pages.length-1;
    document.getElementById('nb-page').textContent=`میان کوه و دریا　·　${bookPage+1} / ${pages.length}`;
    const spread=document.getElementById('nb-spread');spread.classList.remove('nb-turning');if(animate){void spread.offsetWidth;spread.classList.add('nb-turning');}
  }
  function turn(direction){const next=bookPage+direction;if(next<0||next>=pages.length)return;bookPage=next;renderBook(true);}
  document.getElementById('nb-prev').onclick=()=>turn(-1);document.getElementById('nb-next').onclick=()=>turn(1);
  book.addEventListener('keydown',event=>{if(['ArrowLeft','ArrowRight'].includes(event.key)){event.preventDefault();event.stopPropagation();turn(event.key==='ArrowRight'?1:-1);}});
  renderBook();

  const phases=[
    {id:'new',label:'ماه نو',group:'waxing',line:'نور ماه پنهان است تا دوباره پیدایش شود.',shape:''},
    {id:'crescent',label:'هلال افزاینده',group:'waxing',line:'هلالی باریک در آسمان شامگاهی.',shape:'M24 5a19 19 0 1 1 0 38c8-5 11-12 11-19S32 10 24 5z'},
    {id:'first',label:'تربیع اول',group:'waxing',line:'نیمهٔ روشن ماه در آسمان شب.',shape:'M24 5a19 19 0 0 1 0 38z'},
    {id:'gibbous',label:'کوژ افزاینده',group:'waxing',line:'از دیشب گردتر و روشن‌تر است.',shape:'M24 5a19 19 0 1 1 0 38c-5-5-7-12-7-19s2-14 7-19z'},
    {id:'full',label:'بدر',group:'full',line:'امشب قرص ماه کامل است.',shape:'M24 5a19 19 0 1 1 0 38a19 19 0 1 1 0-38'},
    {id:'waning',label:'کوژ کاهنده',group:'waning',line:'از روشنی ماه کم‌کم کاسته می‌شود.',shape:'M24 5a19 19 0 1 0 0 38c5-5 7-12 7-19s-2-14-7-19z'},
    {id:'last',label:'تربیع آخر',group:'waning',line:'نیمی از ماه تا سپیده روشن می‌ماند.',shape:'M24 5a19 19 0 0 0 0 38z'},
    {id:'old',label:'هلال کاهنده',group:'waning',line:'این چرخه رو به پایان است و چرخهٔ بعدی آغاز می‌شود.',shape:'M24 5a19 19 0 1 0 0 38c-8-5-11-12-11-19S16 10 24 5z'}
  ];
  const moon=document.getElementById('fixed-moon');let phaseGroup='all';
  function moonGraphic(phase){const id='sample-moon-'+phase.id;return `<svg viewBox="0 0 48 48" role="img" aria-label="${phase.label}، تصویر نمونه"><defs><clipPath id="${id}"><path d="${phase.shape}"/></clipPath></defs><circle cx="24" cy="24" r="19" fill="#18221e" stroke="#3d4e44" stroke-width=".3"/>${phase.shape?`<image href="/showcase/assets/moon-classic.jpg" x="5" y="5" width="38" height="38" clip-path="url(#${id})"/>`:''}</svg>`;}
  moon.innerHTML='<div class="nm-header"><div><span>عکس‌های ماه</span><h3>شکل‌های ماه را ثبت کنید.</h3><p>از هلال باریک تا بدر کامل.</p></div><span class="nm-count">8 حالت ماه</span></div><div class="nm-filters" role="group" aria-label="فیلتر نمونه‌های ماه"><button data-fixed-phase="all" aria-pressed="true">همه</button><button data-fixed-phase="waxing" aria-pressed="false">افزاینده</button><button data-fixed-phase="full" aria-pressed="false">بدر</button><button data-fixed-phase="waning" aria-pressed="false">کاهنده</button></div><div class="nm-gallery" id="nm-gallery" aria-live="polite"></div><div class="nm-footer"><span>تصویر نمونهٔ حالت‌های ماه</span><a href="https://images.nasa.gov/details/PIA00405" target="_blank" rel="noopener">تصویر سطح ماه از NASA / JPL / USGS ↗</a></div>';
  function renderMoon(){moon.querySelectorAll('[data-fixed-phase]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.fixedPhase===phaseGroup)));document.getElementById('nm-gallery').innerHTML=phases.filter(phase=>phaseGroup==='all'||phase.group===phaseGroup).map(phase=>`<article class="nm-phase">${moonGraphic(phase)}<strong>${phase.label}</strong><p>${phase.line}</p></article>`).join('');}
  moon.querySelectorAll('[data-fixed-phase]').forEach(button=>button.onclick=()=>{phaseGroup=button.dataset.fixedPhase;renderMoon();});renderMoon();

  const tickets=[
    {type:'train',kind:'بلیت قطار سریع‌السیر',code:'G1026',from:'هانگژو شرقی',to:'هوانگ‌شان شمالی',date:'2025.10.03',time:'09:20',seat:'درجهٔ دو، واگن ۰۶، صندلی 08F',note:'سفر پاییزی در کوهستان'},
    {type:'train',kind:'بلیت قطار سریع‌السیر',code:'G2025',from:'هوانگ‌شان شمالی',to:'شانگهای هونگ‌چیائو',date:'2025.10.05',time:'16:40',seat:'درجهٔ دو، واگن ۰۳، صندلی 12A',note:'بازگشت از تعطیلات'},
    {type:'flight',kind:'بلیت پرواز',code:'MU2025',from:'شانگهای هونگ‌چیائو',to:'شیامن گائوچی',date:'2025.11.08',time:'14:30',seat:'اکونومی، صندلی 18A',note:'سفر بعدی به‌سوی دریا'}
  ];
  const wallet=document.getElementById('fixed-tickets');let ticketType='all';
  wallet.innerHTML='<div class="nt-header"><div><span>بلیت‌های سفر</span><h3>بلیت هر سفر را در کیف بلیت‌ها بگذارید.</h3></div><span class="nt-count">3 بلیت نمونه</span></div><div class="nt-filters" role="group" aria-label="فیلتر بلیت‌های نمونه"><button data-fixed-ticket="all" aria-pressed="true">همه</button><button data-fixed-ticket="train" aria-pressed="false">بلیت قطار</button><button data-fixed-ticket="flight" aria-pressed="false">بلیت هواپیما</button></div><div class="nt-list" id="nt-list" aria-live="polite"></div><p class="nt-note">بلیت‌های نمونه برای نمایش</p>';
  function renderTickets(){wallet.querySelectorAll('[data-fixed-ticket]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.fixedTicket===ticketType)));document.getElementById('nt-list').innerHTML=tickets.filter(ticket=>ticketType==='all'||ticket.type===ticketType).map(ticket=>`<article class="nt-ticket"><div class="nt-ticket-head"><span>${ticket.kind} / ${ticket.type==='train'?'RAIL':'AIR'}</span><span>${ticket.date}　${ticket.time}</span></div><div class="nt-route"><strong>${ticket.from}</strong><div><b>${ticket.code}</b><span>${ticket.type==='train'?'────────→':'──── ✈ ────'}</span></div><strong>${ticket.to}</strong></div><div class="nt-ticket-foot"><span>${ticket.seat}</span><span>${ticket.note}</span></div></article>`).join('');}
  wallet.querySelectorAll('[data-fixed-ticket]').forEach(button=>button.onclick=()=>{ticketType=button.dataset.fixedTicket;renderTickets();});renderTickets();
}
