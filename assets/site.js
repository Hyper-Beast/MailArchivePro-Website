const $ = selector => document.querySelector(selector);
const lang = $('.languages');
const support = $('.support');
const nav = $('#nav');
const menu = $('.hamburger');

function toggleMenu(open) {
  nav.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
}
menu.addEventListener('click', () => toggleMenu(!nav.classList.contains('open')));
document.addEventListener('click', event => {
  if (!lang.contains(event.target)) lang.open = false;
  if (!support.contains(event.target)) support.open = false;
  if (!menu.contains(event.target)) toggleMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    if (support.open) {
      support.open = false;
      support.querySelector('summary').focus({preventScroll:true});
    }
    if (lang.open) lang.querySelector('summary').focus();
    if (nav.classList.contains('open')) menu.focus();
    lang.open = false;
    toggleMenu(false);
  }
});
support.addEventListener('focusout', event => {
  if (event.relatedTarget && !support.contains(event.relatedTarget)) support.open = false;
});

function mailComparison(panel) {
  const pairs = [...panel.querySelectorAll('.mail-pair')];
  const choices = [...panel.querySelectorAll('.mail-choices button')];
  const sources = [...panel.querySelectorAll('[data-pos]')];
  const wipe = panel.querySelector('.wipe');
  const slider = wipe.querySelector('input');
  const both = panel.querySelector('.together');
  const hint = panel.querySelector('.pair-hint');
  let preferredSide;
  const initial = Number(slider.defaultValue);
  function position(value) {
    slider.value = value;
    panel.style.setProperty('--position', value + '%');
    const share = sources.map((b,i) => b.textContent + ' ' + (i ? 100-value : value) + '%');
    slider.setAttribute('aria-valuetext', share.join(', '));
    sources.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.pos === String(value))));
  }
  function layout(side) {
    panel.classList.toggle('side', side);
    hint.hidden = wipe.hidden = side;
    if (side) sources.forEach(b => b.setAttribute('aria-pressed', 'false'));
    else position(slider.valueAsNumber);
  }
  function select(i) {
    choices.forEach((b,j) => b.setAttribute('aria-pressed', String(i === j)));
    pairs.forEach((p,j) => p.hidden = i !== j);
    slider.setAttribute('aria-label', [choices[i]?.textContent, hint.textContent].filter(Boolean).join(' · '));
    // A moving split across rows of different heights can associate the wrong
    // value with a label. Start other examples with both messages intact.
    layout(preferredSide ?? (pairs[i].dataset.case !== 'image'));
    if (!wipe.hidden) position(initial);
  }
  panel.classList.add('interactive');
  panel.querySelector('.pair-bar').hidden = false;
  if (choices.length) panel.querySelector('.mail-choices').hidden = false;
  select(0);
  choices.forEach((b,i) => b.addEventListener('click', () => select(i)));
  slider.addEventListener('input', () => position(slider.valueAsNumber));
  both.addEventListener('click', () => {
    preferredSide = !wipe.hidden;
    layout(preferredSide);
    if (!wipe.hidden) position(initial);
  });
  sources.forEach(b => b.addEventListener('click', () => {
    const reset = b.getAttribute('aria-pressed') === 'true';
    layout(false);
    position(reset ? initial : Number(b.dataset.pos));
  }));
}
document.querySelectorAll('.mail-demo').forEach(mailComparison);

function openLinkedAnswer() {
  const target = document.getElementById(location.hash.slice(1));
  if (target?.matches('.faq details')) target.open = true;
}
openLinkedAnswer();
window.addEventListener('hashchange', openLinkedAnswer);

function prompts(panel) {
  const choices = panel.querySelector('.choices');
  const buttons = [...choices.querySelectorAll('button')];
  const copy = panel.querySelector('.copy');
  const status = copy.querySelector('span');
  const label = status.textContent;
  let active, reset;
  function choose(button) {
    active = document.getElementById(button.getAttribute('aria-controls'));
    for (const other of buttons) {
      other.setAttribute('aria-pressed', String(other === button));
      document.getElementById(other.getAttribute('aria-controls')).hidden = other !== button;
    }
    clearTimeout(reset);
    status.textContent = label;
  }
  buttons.forEach(button => button.addEventListener('click', () => choose(button)));
  choose(buttons[0]);
  choices.hidden = false;
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    const sample = active;
    const prompt = sample.querySelector('blockquote');
    let message = copy.dataset.done;
    try {
      await navigator.clipboard.writeText(prompt.textContent);
    } catch {
      if (active !== sample) return;
      window.getSelection()?.selectAllChildren(prompt);
      message = copy.dataset.fail;
    }
    if (active !== sample) return;
    status.textContent = message;
    clearTimeout(reset);
    reset = setTimeout(() => status.textContent = label, 3000);
  });
}
document.querySelectorAll('.examples').forEach(prompts);

// The complete fictional conversation is readable even without animation or JS.
function conversation(panel) {
  const control = panel.querySelector('button');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const duration = 8500;
  let tracks = [], paused = false, visible = false;
  function state(mode) {
    panel.dataset.state = mode;
    control.textContent = control.dataset[mode];
    control.hidden = false;
  }
  function finish() {
    for (const track of tracks) track.cancel();
    tracks = [];
    state('replay');
  }
  function sync() {
    if (!tracks.length) return;
    for (const track of tracks) {
      if (track.playState === 'finished') continue;
      if (paused || document.hidden || !visible) track.pause();
      else track.play();
    }
    state(paused ? 'resume' : 'pause');
  }
  function play() {
    paused = false;
    const timeline = panel.querySelector('.chat-bar button').animate(
      [{opacity:.72},{opacity:1}], duration);
    tracks.push(timeline);
    timeline.onfinish = finish;
    for (const el of panel.querySelectorAll('[data-at]')) {
      tracks.push(el.animate([{opacity:0,transform:'translateY(5px)'},{opacity:1,transform:'none'}],
        {delay:Number(el.dataset.at),duration:360,easing:'ease-out',fill:'backwards'}));
    }
    for (const el of panel.querySelectorAll('[data-until]')) {
      const delay = Number(el.dataset.start || 0);
      tracks.push(el.animate([{opacity:0},{opacity:1,offset:.16},{opacity:1,offset:.84},{opacity:0}],
        {delay, duration:Number(el.dataset.until)-delay}));
    }
    sync();
  }
  control.addEventListener('click', () => {
    if (!tracks.length) play();
    else { paused = !paused; sync(); }
  });
  document.addEventListener('visibilitychange', sync);
  reduced.addEventListener('change', finish);
  if (reduced.matches) finish();
  const observer = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (visible && !panel.dataset.state) play();
    else sync();
  });
  observer.observe(panel);
}
if ($('.conversation') && 'IntersectionObserver' in window && Element.prototype.animate)
  conversation($('.conversation'));

function gallery() {
  const dots = [...document.querySelectorAll('.dots button')];
  const dialog = $('dialog');
  const view = $('.viewport');
  const big = $('.viewport img');
  let current = 0;
  function select(index) {
    current = (index + dots.length) % dots.length;
    view.classList.remove('zoom');
    const dot = dots[current];
    const label = dot.getAttribute('aria-label');
    dots.forEach(item => item.setAttribute('aria-pressed', String(dot === item)));
    for (const img of [$('.shot'), big]) {
      img.alt = label;
      img.src = dot.dataset.image;
    }
    $('#screenshots figcaption span').textContent = label;
    $('#screenshots figcaption b').textContent = $('.counter').textContent = (current + 1) + ' / ' + dots.length;
  }
  function open(event) {
    event.preventDefault();
    select(current);
    dialog.showModal();
  }
  dots.forEach((button, index) => button.addEventListener('click', () => select(index)));
  for (const button of document.querySelectorAll('.previous,.next')) {
    button.addEventListener('click', () => select(current + (button.matches('.next') ? 1 : -1)));
  }
  $('.frame').addEventListener('click', open);
  dialog.addEventListener('click', event => {
    if (event.target === big) {
      const rect = big.getBoundingClientRect();
      if (view.classList.toggle('zoom')) {
        view.scrollLeft = (event.clientX - rect.left) / rect.width * big.width - view.clientWidth / 2;
        view.scrollTop = (event.clientY - rect.top) / rect.height * big.height - view.clientHeight / 2;
      }
    } else if (!event.target.closest('.previous,.next')) dialog.close();
  });
  $('#screenshots').addEventListener('keydown', event => {
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      select(current + (event.key === 'ArrowRight' ? 1 : -1));
      if (dots.includes(event.target)) dots[current].focus();
    }
  });
  let start;
  $('#screenshots').addEventListener('touchstart', e => { start = e.touches[0]; }, {passive:true});
  $('#screenshots').addEventListener('touchend', e => {
    if (e.touches.length || !start || (dialog.open && view.matches('.zoom'))) return;
    const x = e.changedTouches[0].clientX - start.clientX;
    const y = e.changedTouches[0].clientY - start.clientY;
    if (Math.abs(x) > Math.max(55, Math.abs(y) * 1.4)) select(current + (x < 0 ? 1 : -1));
    start = null;
  });
}
if ($('#screenshots')) gallery();

function holidayOffer() {
  const {start, end, sale} = document.body.dataset;
  const from = Date.parse(start), until = Date.parse(end);
  const time = $('.offer-end');
  const price = $('.lifetime');
  const note = $('.pricing .note');
  const regularPrice = price?.textContent;
  const regularNote = note?.textContent;
  const schema = $('script[type="application/ld+json"]');
  const original = schema.textContent;
  const data = JSON.parse(original);
  const app = data['@type'] === 'SoftwareApplication' ? data : data.about;
  const paid = app?.offers?.find(offer => offer.price !== '0');
  if (paid) {
    paid.price = sale.slice(3);
    paid.validFrom = start;
    paid.validThrough = new Date(until - 1000).toISOString();
  }
  let timer, active;
  function refresh() {
    clearTimeout(timer);
    const now = Date.now();
    const show = now >= from && now < until;
    if (show !== active) {
      active = show;
      if (paid) schema.textContent = show ? JSON.stringify(data) : original;
      if (time) {
        if (show) {
          const date = new Intl.DateTimeFormat(document.documentElement.lang, {
            year:'numeric', month:'short', day:'numeric', hour:'2-digit', minute:'2-digit',
            timeZoneName:'shortOffset'
          }).format(until).replace(/\s(AM|PM)\b/iu, '\u00a0$1');
          time.textContent = time.dataset.label.replace('{date}', date);
        }
        $('.deal').hidden = !show;
        price.textContent = show ? sale : regularPrice;
        note.textContent = show ? note.dataset.holiday : regularNote;
      }
    }
    // Long delays overflow the browser timer. Recheck when a suspended tab wakes up.
    const next = now < from ? from : until;
    if (now < next) timer = setTimeout(refresh, Math.min(next - now, 86400000));
  }
  refresh();
  document.addEventListener('visibilitychange', refresh);
  window.addEventListener('pageshow', refresh);
}
holidayOffer();

const info = $('.ai-info');
if (info) {
  const fees = $('#ai-fees');
  let pinned = false;
  function showFees(open, pin = false) {
    pinned = pin;
    fees.hidden = !open;
    info.setAttribute('aria-expanded', String(open));
  }
  info.addEventListener('pointerenter', e => {
    if (e.pointerType === 'mouse' && !pinned) showFees(true);
  });
  info.parentElement.addEventListener('pointerleave', () => {
    if (!pinned) showFees(false);
  });
  info.addEventListener('click', () => showFees(!pinned, !pinned));
  info.addEventListener('blur', () => showFees(false));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') showFees(false);
  });
  document.addEventListener('pointerdown', e => {
    if (!info.contains(e.target) && !fees.contains(e.target)) showFees(false);
  });
}

// Paint once at each size. The compositor handles the gentle pulse.
function sky() {
  const canvas = $('canvas');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  let animation;
  function draw() {
    animation?.cancel();
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const scale = Math.min(devicePixelRatio, 2);
    canvas.width = w * scale;
    canvas.height = h * scale;
    ctx.scale(scale, scale);
    let seed = 9157;
    const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    const mobile = w < 760;
    const base = document.querySelector('.frame')?.getBoundingClientRect().top + scrollY || 455;
    const y = Math.min(base, h * .82);
    ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < w * .32; i++) {
      const x = random() * w, z = random() * h;
      ctx.fillStyle = 'rgba(165,201,255,' + (.07 + random() ** 4 * .56) + ')';
      ctx.beginPath();
      ctx.arc(x, z, .35 + random() * .85, 0, Math.PI * 2);
      ctx.fill();
    }
    for (const right of [false, true]) {
      ctx.save();
      if (right) { ctx.translate(w, 0); ctx.scale(-1, 1); }
      const spread = mobile ? .54 : 1;
      const tone = right ? '135,68,255' : '23,118,255';
      const light = right ? '209,151,255' : '99,204,255';
      const width = w * .6;
      const ribbon = (t, layer, glow) => {
        const color = ctx.createLinearGradient(0, 0, width, 0);
        const strength = glow ? .038 : (.05 + .33 * Math.pow(t, 4)) * (layer ? .58 : 1);
        color.addColorStop(0, 'rgba(' + (glow ? tone : light) + ',' + strength + ')');
        color.addColorStop(.41, 'rgba(' + tone + ',' + strength * .97 + ')');
        color.addColorStop(.87, 'rgba(' + tone + ',0)');
        ctx.strokeStyle = color;
        ctx.lineWidth = glow ? 6 + 130 * (1 - t) ** 2 : .45 + random() * .94;
        const a = right ? 48 : 0;
        ctx.beginPath();
        ctx.moveTo(-95, y + spread * (layer ? -340 + 400*t : -115 - 205*t + a));
        ctx.bezierCurveTo(width * .23, y + spread * (layer ? 160 - 220*t : -20 - a - 88*t),
          width * .32, y + spread * (layer ? -280 + a + 250*t : 148 - 212*t),
          width, y + 90);
        ctx.stroke();
      };
      for (let layer=0; layer<2; layer++) {
        for (let n=0;n<40;n++) ribbon(n/40,layer,true);
        for (let n=0;n<82;n++) ribbon(n/82,layer,false);
      }
      ctx.restore();
    }
    if (!still.matches && document.body.classList.contains('home')) {
      animation = canvas.animate([{opacity:.82},{opacity:1}], {duration:4400,iterations:Infinity,direction:'alternate',easing:'ease-in-out'});
    }
  }
  new ResizeObserver(draw).observe($('.hero') || canvas);
  still.addEventListener('change', draw);
}
sky();
