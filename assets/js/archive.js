(() => {
  const search = document.getElementById('essay-search');
  const topic = document.getElementById('essay-topic');
  const year = document.getElementById('essay-year');
  const clear = document.getElementById('essay-clear');
  const count = document.getElementById('essay-count');
  const empty = document.getElementById('no-essays');
  const index = JSON.parse(document.getElementById('essay-index').textContent);
  const groups = [...document.querySelectorAll('.archive-group')];
  const entries = [...document.querySelectorAll('.archive-entry')];
  const storageKey = '93-posts';
  const normalise = value => value.toLowerCase().normalize('NFKD')
    .replace(/[’‘'\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();

  for (const entry of Object.values(index)) {
    entry.text = normalise(entry.text + ' ' + entry.tags.join(' '));
  }

  function filter() {
    const words = normalise(search.value).split(' ').filter(Boolean);
    let matches = 0;
    for (const group of groups) {
      const inYear = !year.value || group.dataset.year === year.value;
      let visible = false;
      for (const link of group.querySelectorAll('.archive-entry')) {
        const post = index[link.getAttribute('href')];
        link.hidden = !(inYear && (!topic.value || post.tags.includes(topic.value))
          && words.every(word => post.text.includes(word)));
        if (!link.hidden) {
          visible = true;
          matches++;
        }
      }
      group.hidden = !visible;
    }
    empty.hidden = matches !== 0;
    count.textContent = (matches === entries.length ? '' : matches + ' of ') + entries.length + ' essays';
    clear.disabled = !(search.value || topic.value || year.value);
  }

  for (const control of [search, topic, year]) control.addEventListener('input', filter);
  clear.addEventListener('click', () => {
    search.value = topic.value = year.value = '';
    filter();
    search.focus();
  });

  // Save only in this tab. Search text never becomes part of a URL or request.
  for (const link of entries) {
    link.addEventListener('click', () => {
      const state = { query: search.value, topic: topic.value, year: year.value,
        href: link.getAttribute('href'), scroll: window.scrollY };
      history.replaceState({ ...history.state, archive: state }, '');
      try { sessionStorage.setItem(storageKey, JSON.stringify(state)); } catch {}
    });
  }

  function restore() {
    let state = history.state?.archive;
    if (!state && location.hash === '#resume') {
      try { state = JSON.parse(sessionStorage.getItem(storageKey)); } catch {}
    }
    if (state) {
      search.value = state.query;
      topic.value = state.topic;
      year.value = state.year;
    }
    filter();
    const link = state && entries.find(a => a.getAttribute('href') === state.href);
    if (link && !link.hidden) {
      link.focus({ preventScroll: true });
      window.scrollTo({ top: state.scroll, behavior: "instant" });
      const rect = link.getBoundingClientRect();
      if (rect.bottom < 0 || rect.top > innerHeight) link.scrollIntoView({ block: 'center' });
    }
  }
  document.querySelector('.archive-filters').hidden = false;
  restore();
  window.addEventListener('pageshow', event => { if (event.persisted) restore(); });
})();
