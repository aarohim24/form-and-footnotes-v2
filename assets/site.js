'use strict';
document.documentElement.classList.add('js');

const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
reducedMotion.addEventListener('change', () => {
  if (!reducedMotion.matches) return;
  document.getAnimations()
    .filter(animation => animation.id.startsWith('editorial-'))
    .forEach(animation => animation.cancel());
});

// Bring selected work into view once. Images are fully visible by default.
if ('IntersectionObserver' in window && !reducedMotion.matches) {
  const work = document.querySelectorAll(
    '.image-card img, .visual-card img, .feature-card figure, .station-figure, .unfinished-grid figure, .translation-grid figure, .feature-figure, .fragment-photo',
  );
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      observer.unobserve(entry.target);
      if (reducedMotion.matches) return;
      entry.target.animate(
        [{ opacity: 0.58, translate: '0 8px' }, { opacity: 1, translate: '0 0' }],
        { id: 'editorial-reveal', duration: 500, easing: 'cubic-bezier(.22, .65, .3, 1)' },
      );
    });
  }, { threshold: 0.15 });
  work.forEach(element => {
    if (element.getBoundingClientRect().top >= window.innerHeight) observer.observe(element);
  });
}

// Responsive navigation. The normal links remain visible if JavaScript is unavailable.
const menu = document.querySelector('.menu-toggle');
const nav = document.querySelector('#site-nav');
function setMenu(open) {
  if (!menu || !nav) return;
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('is-open', open);
}
menu?.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
nav?.addEventListener('click', event => { if (event.target.closest('a')) setMenu(false); });

// Accessible search over the static editorial index.
const search = document.querySelector('#search-dialog');
const searchQuery = document.querySelector('#search-query');
const searchResults = document.querySelector('#search-results');
const searchStatus = document.querySelector('.search-status');
const root = document.body.dataset.root;
const index = window.JOURNAL_SEARCH || [];
function renderSearch() {
  const query = searchQuery.value.trim().toLowerCase();
  const words = query.split(/\s+/).filter(Boolean);
  const results = query ? index.filter(item => {
    const searchable = `${item.title} ${item.description} ${item.type}`.toLowerCase();
    return words.every(word => searchable.includes(word));
  }) : index.filter(item => item.type === 'Page').slice(0, 6);
  searchResults.replaceChildren();
  searchStatus.textContent = query ? `${results.length} ${results.length === 1 ? 'result' : 'results'}` : 'Browse the journal';
  results.forEach(item => {
    const li = document.createElement('li');
    const a = document.createElement('a');
    a.href = root + item.route;
    const category = document.createElement('span');
    category.className = 'meta';
    category.textContent = item.type;
    const title = document.createElement('strong');
    title.textContent = item.title;
    const desc = document.createElement('p');
    desc.textContent = item.description;
    a.append(category, title, desc);
    li.append(a);
    searchResults.append(li);
  });
  if (!results.length) {
    const message = document.createElement('li');
    message.textContent = 'No matching entries. Try another word.';
    searchResults.append(message);
  }
}
function openSearch() {
  if (!search || search.open) return;
  search.showModal();
  renderSearch();
  searchQuery.focus();
}
document.querySelector('.search-toggle')?.addEventListener('click', openSearch);
searchQuery?.addEventListener('input', renderSearch);
document.addEventListener('keydown', event => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault(); openSearch();
  }
  if (event.key === 'Escape') setMenu(false);
});
document.querySelectorAll('[data-close-dialog]').forEach(button => button.addEventListener('click', () => button.closest('dialog')?.close()));
document.querySelectorAll('dialog').forEach(dialog => dialog.addEventListener('click', event => {
  if (event.target !== dialog) return;
  const bounds = dialog.getBoundingClientRect();
  if (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
}));

// The six visual stories are ordinary links, enhanced with a keyboard-operated viewer.
const gallery = document.querySelector('#gallery-dialog');
const galleryItems = [...document.querySelectorAll('[data-gallery-item]')];
let currentImage = 0;
function displayImage(index) {
  currentImage = (index + galleryItems.length) % galleryItems.length;
  const item = galleryItems[currentImage];
  const picture = gallery.querySelector('#gallery-image');
  picture.src = item.href;
  picture.alt = item.querySelector('img').alt;
  gallery.querySelector('#gallery-title').textContent = item.dataset.title;
  gallery.querySelector('#gallery-description').textContent = item.dataset.description;
  gallery.querySelector('#gallery-counter').textContent = `${currentImage + 1} / ${galleryItems.length}`;
  if (gallery.open && !reducedMotion.matches) {
    picture.decode().then(() => {
      if (!gallery.open || picture.src !== item.href || reducedMotion.matches) return;
      picture.getAnimations()
        .filter(animation => animation.id === 'editorial-gallery')
        .forEach(animation => animation.cancel());
      picture.animate([{ opacity: 0.45 }, { opacity: 1 }], {
        id: 'editorial-gallery', duration: 220, easing: 'ease-out',
      });
    }).catch(() => { /* An interrupted load keeps the browser's normal image behavior. */ });
  }
}
if (gallery) {
  galleryItems.forEach((item, index) => item.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault(); displayImage(index); gallery.showModal();
  }));
  gallery.querySelector('[data-gallery-prev]').addEventListener('click', () => displayImage(currentImage - 1));
  gallery.querySelector('[data-gallery-next]').addEventListener('click', () => displayImage(currentImage + 1));
  gallery.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') { event.preventDefault(); displayImage(currentImage - 1); }
    if (event.key === 'ArrowRight') { event.preventDefault(); displayImage(currentImage + 1); }
  });
}

// Fragment filtering is local, with no network requests or lost links.
const fragmentCards = [...document.querySelectorAll('[data-kind]')];
const filters = [...document.querySelectorAll('[data-filter]')];
filters.forEach(button => button.addEventListener('click', () => {
  filters.forEach(filter => filter.setAttribute('aria-pressed', String(filter === button)));
  let count = 0;
  fragmentCards.forEach(card => {
    card.hidden = button.dataset.filter !== 'all' && card.dataset.kind !== button.dataset.filter;
    if (!card.hidden) count++;
  });
  document.querySelector('.filter-count').textContent = `${count} ${count === 1 ? 'entry' : 'entries'}`;
}));

// Five architectural readings with an accessible tab interface and deep links.
const studyTabs = [...document.querySelectorAll('[data-study]')];
if (studyTabs.length) {
  const studyList = document.querySelector('.study-controls');
  studyList.setAttribute('role', 'tablist');
  function selectStudy(tab, updateAddress = false) {
    studyTabs.forEach(item => {
      const selected = item === tab;
      item.setAttribute('aria-selected', String(selected));
      item.tabIndex = selected ? 0 : -1;
      document.getElementById(item.dataset.study).hidden = !selected;
    });
    if (updateAddress) history.replaceState(null, '', `#${tab.dataset.study}`);
  }
  studyTabs.forEach((tab, index) => {
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-controls', tab.dataset.study);
    const panel = document.getElementById(tab.dataset.study);
    panel.setAttribute('role', 'tabpanel');
    panel.setAttribute('aria-labelledby', tab.id);
    tab.addEventListener('click', () => selectStudy(tab, true));
    tab.addEventListener('keydown', event => {
      const keys = ['ArrowRight', 'ArrowLeft', 'Home', 'End'];
      if (!keys.includes(event.key)) return;
      event.preventDefault();
      const next = event.key === 'Home' ? 0 : event.key === 'End' ? studyTabs.length - 1 : (index + (event.key === 'ArrowRight' ? 1 : -1) + studyTabs.length) % studyTabs.length;
      selectStudy(studyTabs[next], true); studyTabs[next].focus();
    });
  });
  function selectFromAddress() {
    const selected = studyTabs.find(tab => `#${tab.dataset.study}` === location.hash);
    selectStudy(selected || studyTabs[0]);
  }
  selectFromAddress();
  window.addEventListener('hashchange', selectFromAddress);
}

// Static hosting cannot store private submissions. Prepare a reviewable email draft,
// with explicit send/copy actions and an attachment reminder for photographs.
document.querySelectorAll('[data-submission]').forEach(form => {
  const preview = form.querySelector('.draft-preview');
  const mail = form.querySelector('.draft-mail');
  const text = form.querySelector('.draft-text');
  const status = form.querySelector('.draft-status');
  let draft = '';
  form.addEventListener('submit', event => {
    event.preventDefault();
    const archive = form.dataset.submission === 'archive';
    const subject = archive ? 'Photograph for the Form & Footnotes archive' : 'Contribution to Form & Footnotes Club';
    const fields = [...new FormData(form)].filter(([, value]) => String(value).trim()).map(([name, value]) => `${name}: ${String(value).trim()}`);
    draft = `Hello Form & Footnotes,\n\n${fields.join('\n\n')}${archive ? '\n\nI will attach my original photograph to this email.' : ''}\n\nThank you.`;
    text.textContent = `Subject: ${subject}\n\n${draft}`;
    mail.href = `mailto:hello@formandfootnotes.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(draft)}`;
    preview.hidden = false;
    status.textContent = '';
    mail.focus({ preventScroll: true });
    preview.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  });
  form.addEventListener('input', () => { if (!preview.hidden) { preview.hidden = true; status.textContent = ''; } });
  form.querySelector('.draft-copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(text.textContent);
      status.textContent = 'Draft copied. Paste it into your email app.';
    } catch {
      status.textContent = 'Select and copy the draft above, or open your email app.';
    }
  });
});

// A modest reading progress indicator on articles.
const article = document.querySelector('[data-reading-progress]');
if (article) {
  const progress = document.createElement('div');
  progress.className = 'reading-progress';
  progress.setAttribute('aria-hidden', 'true');
  document.body.append(progress);
  function updateProgress() {
    const articleEnd = article.offsetTop + article.offsetHeight - window.innerHeight;
    const percent = Math.min(100, Math.max(0, window.scrollY / Math.max(articleEnd, 1) * 100));
    progress.style.width = `${percent}%`;
  }
  window.addEventListener('scroll', updateProgress, { passive: true });
  window.addEventListener('resize', updateProgress);
  updateProgress();
}
