(() => {
  // lọc bài viết
  const filters = document.querySelectorAll('[data-filter]');
  filters.forEach(btn => btn.addEventListener('click', () => {
    const v = btn.dataset.filter;
    filters.forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
    document.querySelectorAll('.card[data-cat]').forEach(c => { c.hidden = v !== 'all' && c.dataset.cat !== v; });
  }));

  // lưới video mới nhất của 2 kênh
  const grid = document.getElementById('vgrid');
  const more = document.getElementById('more');
  if (!grid) return;
  const NAMES = { khampha: 'Khám Phá', quansu: 'Quân Sự' };
  const STEP = 9;
  let all = [], view = [], shown = STEP, ch = 'all';

  const card = v => {
    const a = document.createElement('a');
    a.className = 'vcard ' + (v.channel === 'quansu' ? 'qs' : 'kp');
    a.href = 'https://www.youtube.com/watch?v=' + v.id; a.target = '_blank'; a.rel = 'noopener noreferrer';
    const th = document.createElement('div'); th.className = 'vthumb';
    const img = document.createElement('img'); img.loading = 'lazy'; img.alt = '';
    img.src = 'https://i.ytimg.com/vi/' + v.id + '/hqdefault.jpg'; th.append(img);
    if (v.duration) { const d = document.createElement('span'); d.className = 'dur'; d.textContent = v.duration; th.append(d); }
    const age = (Date.now() - Date.parse(v.published || 0)) / 864e5;
    if (age >= 0 && age < 3) { const n = document.createElement('span'); n.className = 'new'; n.textContent = 'MỚI'; th.append(n); }
    const body = document.createElement('div'); body.className = 'vbody';
    const tag = document.createElement('span'); tag.className = 'vtag'; tag.textContent = NAMES[v.channel] || 'PHUCVIA';
    const h = document.createElement('h3'); h.textContent = v.title || 'Video PHUCVIA MEDIA';
    body.append(tag, h); a.append(th, body); return a;
  };

  const render = () => {
    view = all.filter(v => ch === 'all' || v.channel === ch);
    grid.innerHTML = '';
    view.slice(0, shown).forEach(v => grid.append(card(v)));
    if (!view.length) grid.innerHTML = '<div class="note">Chưa có video công khai trong danh sách. Xem trực tiếp trên YouTube ở mục Hai kênh.</div>';
    more.hidden = view.length <= shown;
  };

  document.querySelectorAll('.tab[data-ch]').forEach(t => t.addEventListener('click', () => {
    ch = t.dataset.ch; shown = STEP;
    document.querySelectorAll('.tab[data-ch]').forEach(b => b.setAttribute('aria-pressed', String(b === t)));
    render();
  }));
  more.addEventListener('click', () => { shown += STEP; render(); });

  fetch('data/videos.json', { cache: 'no-store' }).then(r => { if (!r.ok) throw new Error(); return r.json(); }).then(data => {
    const seen = new Set();
    all = (data.videos || []).filter(v => v.public === true && /^[A-Za-z0-9_-]{11}$/.test(v.id) && NAMES[v.channel] && !seen.has(v.id) && seen.add(v.id))
      .sort((a, b) => String(b.published || '').localeCompare(String(a.published || '')));
    const st = document.getElementById('st-vid'); if (st && all.length) st.textContent = all.length + '+';
    render();
  }).catch(() => { grid.innerHTML = '<div class="note">Không tải được danh sách video. Xem trực tiếp trên YouTube ở mục Hai kênh.</div>'; });
})();
