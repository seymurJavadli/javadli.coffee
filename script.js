'use strict';

const profile = 'https://www.instagram.com/coffeearchive.by.j/';

/* PAYLAŞIMLAR. Ən yenisi yuxarıda.
   Yeni rəy üçün bir blok əlavə et, sırası ilə “Paylaşdıqlarım” bölməsində durur.
   “Arxivdən” bölməsində featured: true yazılan rəy böyük görünür. Heç birində yoxdursa, ən yeni rəy görünür.
   size: photo faylının eni və hündürlüyü. cover: Instagram postunun ilk slaydı (4:5), lövhədə görünür.
   Rəy olmayan paylaşımda roaster, coffee, process, score və note yazılmır. */
const posts = [
  {
    roaster: 'MAME Coffee',
    coffee: 'Kenya, Kamundu AA',
    process: 'Washed',
    score: '7.1',
    photo: './assets/mame-kamundu-aa.webp',
    size: [1098, 868],
    cover: './assets/post-mame.webp',
    url: 'https://www.instagram.com/p/DhVW5QdnorP/',
    az: {
      headline: 'MAME-nin məyus edən son qəhvəsi.',
      note: 'Keniya qəhvəsindən turş və parlaq dad gözləyirdim. Fincanda isə ikisi də çox az idi: qəhvə təxminən bir ay əvvəl qovrulmuşdu.',
      alt: 'Əlimdə MAME Coffee-nin Kamundu AA qəhvə qutusu, ön və arxa tərəfi'
    },
    en: {
      headline: 'MAME’s last coffee, and a letdown.',
      note: 'From a Kenyan I expect acidity and brightness. In the cup there was very little of either: it had been roasted about a month earlier.',
      alt: 'Holding a tin of Kamundu AA from MAME Coffee, front and back'
    }
  },
  {
    featured: true,
    roaster: 'Baristica Coffee Roastery',
    coffee: 'Ethiopia, Sidama Buncho',
    process: 'Honey',
    score: '8.6',
    photo: './assets/baristica-sidama-buncho.webp',
    size: [792, 721],
    cover: './assets/post-baristica.webp',
    url: 'https://www.instagram.com/p/DhOEQPvnghO/',
    az: {
      headline: 'Uğrunda bir kilometr geri qayıtdığım qəhvə.',
      note: 'Fincanımda ən çox qırmızı almanın şirin-turş dadını hiss etdim.',
      alt: 'Əlimdə Baristica-nın Ethiopia, Sidama Buncho qəhvə paketi'
    },
    en: {
      headline: 'The coffee I walked a kilometre back for.',
      note: 'The sweet-tart taste of red apple stood out most in my cup.',
      alt: 'Holding a bag of Ethiopia, Sidama Buncho from Baristica'
    }
  },
  {
    photo: './assets/post-xos-geldin.webp',
    url: 'https://www.instagram.com/p/DhF6c9EngLk/',
    az: { headline: 'Arxivə xoş gəldin.', alt: 'İlk paylaşımın üz qabığı: Coffee Archive loqosu' },
    en: { headline: 'Welcome to the archive.', alt: 'Cover of the first post: the Coffee Archive logo' }
  }
];
const showNext = true; // sondakı “Növbəti rəy” lövhəsi; gizlətmək üçün false

const featured = posts.find(post => post.featured) || posts.find(post => post.score);

const content = {
  az: {
    headline: featured.az.headline, note: featured.az.note, reviewAlt: featured.az.alt, lang: 'az', nav: 'Əsas menyu', language: 'Dil seçimi',
    top: 'Yuxarı qayıt', skip: 'Məzmuna keç', archive: 'Arxiv', about: 'Haqqında',
    journal: 'Şəxsi qəhvə gündəliyi', place: 'Bakı, Azərbaycan',
    bag: 'Bir paket.', cup: 'Bir fincan.', memory: 'Bir xatirə.',
    lead: 'Daddığım qəhvələr, saxladığım paketlər və hər fincanın öz kiçik hekayəsi.',
    explore: 'Instagram-da kəşf et', featured: 'Arxivdən', rating: 'Şəxsi balım',
    ratingNote: 'Bu bal yalnız şəxsi dad təcrübəmə əsaslanır. Qəhvənin peşəkar keyfiyyət balı (Q‑score) deyil.',
    federal: 'Federal Coffee Company qəhvəsinin ağ paketi',
    hero: 'Matunda qəhvəsinin çiçək naxışlı paketi',
    profile: 'Instagram profilinə keç', post: 'Rəyi Instagram-da oxu',
    title: 'Arxiv haqqında.', hello: 'Salam, mən Seymur.',
    story: 'Qəhvə bitəndə paketini saxlayıram. Bəzən dadını, bəzən onu haradan aldığımı, bəzən də həmin günü xatırlamaq üçün.',
    end: 'Coffee Archive bu xatirələri və qəhvə ilə bağlı şəxsi təcrübələrimi paylaşdığım kiçik bir arxivdir.',
    since: 'Bakı, 2026',
    sharedTitle: 'Paylaşdıqlarım.', next: 'Növbəti rəy hazırlanır...', prevPost: 'Əvvəlki paylaşım', nextPost: 'Növbəti paylaşım',
    capLeft: 'Yirgacheffe, Efiopiya', capCentre: 'Matunda, Keniya', capRight: 'Dhilgee Wete Konga, Efiopiya',
    united: 'United Coffee Beans qəhvəsinin kraft paketi',
    radioLabel: 'Canlı radio', radioTitle: 'Qəhvənin yanında caz.', radioNote: 'Azərbaycan cazı, YouTube-da canlı yayım:',
    radioPlay: 'Dinlə', radioStop: 'Dayandır'
  },
  en: {
    headline: featured.en.headline, note: featured.en.note, reviewAlt: featured.en.alt, lang: 'en-GB', nav: 'Main navigation', language: 'Language',
    top: 'Back to top', skip: 'Skip to content', archive: 'Archive', about: 'About',
    journal: 'Personal coffee journal', place: 'Baku, Azerbaijan',
    bag: 'One bag.', cup: 'One cup.', memory: 'One memory.',
    lead: "Coffees I've tasted, bags I've kept and the little story behind every cup.",
    explore: 'Explore on Instagram', featured: 'From the archive', rating: 'My rating',
    ratingNote: "This score is based solely on my own tasting experience. It is not the coffee's professional quality score (Q‑score).",
    federal: 'White coffee bag from Federal Coffee Company',
    hero: 'Floral design on the Matunda coffee bag',
    profile: 'View Instagram profile', post: 'Read the review on Instagram',
    title: 'About the archive.', hello: "Hi, I'm Seymur.",
    story: 'When I finish a coffee, I keep the bag. Sometimes to remember the taste, sometimes where I bought it, and sometimes simply the day itself.',
    end: 'Coffee Archive is a small personal archive where I share those memories and my experiences with coffee.',
    since: 'Baku, 2026',
    sharedTitle: 'Shared so far.', next: 'The next review is on its way...', prevPost: 'Previous post', nextPost: 'Next post',
    capLeft: 'Yirgacheffe, Ethiopia', capCentre: 'Matunda, Kenya', capRight: 'Dhilgee Wete Konga, Ethiopia',
    united: 'Kraft coffee bag from United Coffee Beans',
    radioLabel: 'Live radio', radioTitle: 'Jazz to go with the coffee.', radioNote: 'Azerbaijani jazz, live on YouTube:',
    radioPlay: 'Listen', radioStop: 'Stop'
  }
};

const byId = id => document.getElementById(id);
for (const key of ['roaster', 'coffee', 'process', 'score']) {
  byId(key).textContent = featured[key];
}
[byId('photo').width, byId('photo').height] = featured.size;
byId('photo').src = featured.photo;
byId('review').href = featured.url || profile;
byId('review').dataset.text = featured.url ? 'post' : 'profile';
const buttons = document.querySelectorAll('.languages button');
const storageKey = 'coffee-archive.language';

/* Bütün paylaşımları lövhə kimi düzür */
function renderPosts(code) {
  const make = (tag, className, text) => {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text) el.textContent = text;
    return el;
  };
  const tiles = posts.map(post => {
    const item = make('li');
    const link = make('a');
    link.href = post.url || profile;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    const cover = make('div', 'cover');
    const img = make('img');
    Object.assign(img, { loading: 'lazy', width: 720, height: 900, src: post.cover || post.photo, alt: post[code].alt });
    cover.append(img);
    link.append(cover);
    link.append(make('span', 'tile-title out', post[code].headline));
    if (post.score) link.append(make('span', 'tile-score', '★ ' + post.score));
    item.append(link);
    return item;
  });
  if (showNext) {
    const item = make('li', 'next');
    item.append(make('p', '', content[code].next));
    tiles.push(item);
  }
  byId('posts').replaceChildren(...tiles);
}

function render(code) {
  const copy = content[code];
  document.documentElement.lang = copy.lang;
  document.title = 'Coffee Archive by Javadli — ' + copy.journal;
  document.querySelector('meta[name="description"]').content = copy.lead;
  document.querySelectorAll('[data-text]').forEach(el => el.textContent = copy[el.dataset.text]);
  document.querySelectorAll('[data-label]').forEach(el => el.setAttribute('aria-label', copy[el.dataset.label]));
  document.querySelectorAll('[data-alt]').forEach(el => el.alt = copy[el.dataset.alt]);
  renderPosts(code);
  buttons.forEach(button => button.setAttribute('aria-pressed', button.lang === copy.lang));
}

let initial = 'az';
try {
  if (localStorage.getItem(storageKey) === 'en') initial = 'en';
} catch { /* Storage may be unavailable inside an in-app browser. */ }
render(initial);
buttons.forEach(button => button.addEventListener('click', () => {
  if (button.lang === document.documentElement.lang) return;
  const code = button.lang.split('-')[0];
  render(code);
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
    byId('main').animate?.([{opacity: .7}, {opacity: 1}], {duration: 300});
  }
  try { localStorage.setItem(storageKey, code); } catch { /* Session only. */ }
}));

/* Canlı radio: YouTube yalnız “Dinlə” basılanda yüklənir.
   Ünvan kanala bağlıdır, kanal yayımı yenidən başlatsa da dəyişmir.
   YouTube qaydası: pleyer görünməlidir, ən azı 200 × 200 px olmalıdır, üstü örtülməməlidir. */
const radioChannel = 'UCbWYGVUgkd1EjduTw7SskcQ';
function toggleRadio(on) {
  byId('screen').replaceChildren();
  if (on) {
    const frame = document.createElement('iframe');
    frame.title = 'Shirvani Soul, YouTube';
    frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.src = 'https://www.youtube-nocookie.com/embed/live_stream?channel=' + radioChannel + '&autoplay=1&playsinline=1';
    byId('screen').append(frame);
  }
  byId('player').hidden = !on;
  document.body.classList.toggle('radio-on', on);
  const text = byId('listen').querySelector('span');
  text.dataset.text = on ? 'radioStop' : 'radioPlay';
  text.textContent = content[document.documentElement.lang.split('-')[0]][text.dataset.text];
}
byId('listen').addEventListener('click', () => toggleRadio(byId('player').hidden));
byId('radio-close').addEventListener('click', () => { toggleRadio(false); byId('listen').focus({ preventScroll: true }); });

/* Paylaşımlar karuseli: oxlar və siçanla çəkmək (barmaqla sürüşdürməni brauzer özü edir) */
const track = byId('posts');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const step = () => track.children[1].offsetLeft - track.children[0].offsetLeft;
const slide = way => track.scrollBy({ left: way * step(), behavior: calm.matches ? 'auto' : 'smooth' });
const updateArrows = () => {
  byId('prev').disabled = track.scrollLeft < 4;
  byId('next').disabled = track.scrollLeft > track.scrollWidth - track.clientWidth - 4;
};
byId('prev').addEventListener('click', () => slide(-1));
byId('next').addEventListener('click', () => slide(1));
track.addEventListener('scroll', updateArrows, { passive: true });
addEventListener('resize', updateArrows);
updateArrows();

let drag = null;
let dragged = false;
track.addEventListener('dragstart', event => event.preventDefault());
track.addEventListener('pointerdown', event => {
  dragged = false;
  if (event.pointerType === 'mouse' && event.button === 0) drag = { x: event.clientX, left: track.scrollLeft };
});
addEventListener('pointermove', event => {
  if (!drag) return;
  const moved = event.clientX - drag.x;
  if (!dragged && Math.abs(moved) < 6) return;
  dragged = true;
  track.classList.add('dragging');
  track.scrollLeft = drag.left - moved;
});
const drop = event => {
  if (!drag) return;
  const moved = event.clientX - drag.x;
  const cards = moved / step();
  const target = Math.round(drag.left / step()) - (Math.abs(cards) < .12 ? 0 : Math.sign(cards) * Math.max(1, Math.round(Math.abs(cards))));
  drag = null;
  if (!dragged) return;
  track.scrollTo({ left: target * step(), behavior: calm.matches ? 'auto' : 'smooth' });
  setTimeout(() => track.classList.remove('dragging'), 450);
};
addEventListener('pointerup', drop);
addEventListener('pointercancel', drop);
/* Çəkəndən sonra kart təsadüfən açılmasın */
track.addEventListener('click', event => { if (dragged) event.preventDefault(); }, true);
