<!DOCTYPE html>
<html lang="uz">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GameVault — O‘yinlar Katalogi</title>
  <style>
    :root {
      --bg: #0f1115;
      --surface: #171a21;
      --surface-2: #1f242e;
      --border: #2a303d;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --accent: #f59e0b;
      --accent-hover: #fbbf24;
      --blue: #3b82f6;
      --green: #10b981;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      background: var(--bg);
      color: var(--text);
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      line-height: 1.5;
      padding-bottom: 48px;
    }

    .container { max-width: 1120px; margin: 0 auto; padding: 18px 16px; }

    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 18px;
      flex-wrap: wrap;
    }

    .logo {
      font-size: 22px;
      font-weight: 800;
      letter-spacing: -0.5px;
      color: var(--text);
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .logo span { color: var(--accent); }

    .search-wrapper { position: relative; width: 100%; margin-bottom: 16px; }
    .search-box { display: flex; gap: 8px; }

    .search-input {
      flex: 1;
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 12px 14px;
      border-radius: 12px;
      font-size: 15px;
      outline: none;
      transition: border-color 0.2s;
    }

    .search-input:focus { border-color: var(--accent); }

    .search-btn {
      background: var(--accent);
      color: #111;
      border: none;
      padding: 0 18px;
      border-radius: 12px;
      font-weight: 700;
      font-size: 14px;
      cursor: pointer;
    }

    .search-btn:hover { background: var(--accent-hover); }

    .suggestions-dropdown {
      position: absolute;
      top: calc(100% + 6px);
      left: 0;
      right: 0;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      box-shadow: 0 14px 30px rgba(0, 0, 0, 0.55);
      z-index: 50;
      overflow: hidden;
      display: none;
    }

    .suggestions-dropdown.open { display: block; }

    .suggestion-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px 14px;
      cursor: pointer;
      border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    }

    .suggestion-item:hover { background: var(--surface-2); }

    .suggestion-thumb {
      width: 34px;
      aspect-ratio: 3 / 4;
      border-radius: 6px;
      object-fit: cover;
      flex-shrink: 0;
      background: var(--surface-2);
    }

    .suggestion-title { font-size: 14px; font-weight: 600; color: var(--text); }

    .filter-section { margin-bottom: 20px; }
    .filter-tags { display: flex; flex-wrap: wrap; gap: 8px; }

    .tag-btn {
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--muted);
      padding: 7px 14px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      user-select: none;
    }

    .tag-btn:hover { border-color: var(--accent); color: var(--text); }
    .tag-btn.active { background: var(--accent); border-color: var(--accent); color: #111827; }

    .filter-reset-row {
      margin-top: 10px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }

    .reset-filter-btn {
      background: rgba(245, 158, 11, 0.14);
      border: 1px solid rgba(245, 158, 11, 0.45);
      color: var(--accent-hover);
      padding: 5px 12px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
    }

    .reset-filter-btn:hover { background: var(--accent); color: #111; }
    .active-filter-label { font-size: 12px; color: var(--muted); }

    .section-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 12px;
    }

    .section-head h2 { font-size: 17px; font-weight: 700; }
    .count-badge { font-size: 13px; color: var(--muted); }

    .games-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 12px;
      cursor: grab;
      user-select: none;
    }

    .games-grid.dragging { cursor: grabbing; }

    .game-card {
      display: flex;
      align-items: center;
      gap: 12px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 10px;
      cursor: pointer;
      transition: transform 0.16s, border-color 0.16s, background 0.16s;
    }

    .game-card:hover {
      border-color: var(--accent);
      background: var(--surface-2);
      transform: translateY(-1px);
    }

    .game-thumb-wrap {
      width: 64px;
      aspect-ratio: 3 / 4;
      border-radius: 8px;
      overflow: hidden;
      flex-shrink: 0;
      background: var(--surface-2);
    }

    .game-thumb-wrap img { width: 100%; height: 100%; object-fit: cover; display: block; }

    .game-card-body {
      flex: 1;
      min-width: 0;
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: 4px;
    }

    .game-card-title {
      font-size: 15px;
      font-weight: 700;
      color: var(--text);
      overflow: hidden;
      text-overflow: ellipsis;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
    }

    .game-card-meta { display: flex; align-items: center; gap: 10px; font-size: 12px; color: var(--muted); }
    .game-rating { color: var(--accent); font-weight: 700; }

    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.78);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 16px;
      z-index: 100;
    }

    .modal-backdrop.open { display: flex; }

    .modal-box {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      width: 100%;
      max-width: 680px;
      max-height: 90vh;
      overflow-y: auto;
      padding: 18px;
      position: relative;
    }

    .modal-close {
      position: sticky;
      top: 0;
      float: right;
      background: var(--surface-2);
      border: 1px solid var(--border);
      color: var(--text);
      width: 34px;
      height: 34px;
      border-radius: 50%;
      font-size: 18px;
      cursor: pointer;
      z-index: 5;
    }

    .modal-cover {
      width: 100%;
      max-height: 270px;
      object-fit: cover;
      border-radius: 12px;
      margin-bottom: 12px;
      display: block;
    }

    .screenshots-row {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(115px, 1fr));
      gap: 8px;
      margin-bottom: 14px;
    }

    .screenshot-item {
      width: 100%;
      aspect-ratio: 16 / 9;
      object-fit: cover;
      border-radius: 8px;
      border: 1px solid var(--border);
      cursor: pointer;
    }

    .screenshot-item:hover { border-color: var(--accent); }

    .modal-title { font-size: 22px; font-weight: 800; margin-bottom: 6px; }
    .modal-sub { font-size: 13px; color: var(--muted); margin-bottom: 12px; }
    .modal-desc { font-size: 14px; color: #cbd5e1; margin-bottom: 16px; }

    .specs-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 16px; }
    @media (max-width: 540px) { .specs-grid { grid-template-columns: 1fr; } }

    .spec-card {
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      font-size: 12.5px;
    }

    .spec-card h4 { color: var(--accent); margin-bottom: 6px; font-size: 13px; }
    .links-title { font-size: 14px; font-weight: 700; margin-bottom: 8px; }
    .download-links { display: flex; flex-wrap: wrap; gap: 10px; }

    .dl-btn {
      flex: 1;
      min-width: 150px;
      text-align: center;
      text-decoration: none;
      background: var(--blue);
      color: #fff;
      font-weight: 700;
      font-size: 13.5px;
      padding: 11px 14px;
      border-radius: 10px;
    }

    .dl-btn.fitgirl { background: #8b5cf6; }
    .dl-btn.xatab { background: var(--green); }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="logo">🎮 Game<span>Vault</span></div>
    </header>

    <div class="search-wrapper" id="searchWrapper">
      <div class="search-box">
        <input
          type="text"
          id="searchInput"
          class="search-input"
          placeholder="Istalgan o'yin nomini yozing (masalan: Far Cry 3, Dying Light...)"
          autocomplete="off"
        />
        <button id="searchBtn" class="search-btn">Qidirish</button>
      </div>
      <div id="suggestionsDropdown" class="suggestions-dropdown"></div>
    </div>

    <div class="filter-section">
      <div class="filter-tags" id="filterTags">
        <button class="tag-btn active" data-tag="all">Barchasi</button>
        <button class="tag-btn" data-tag="multiplayer">Multiplayer</button>
        <button class="tag-btn" data-tag="co-op">Co-op</button>
        <button class="tag-btn" data-tag="3d">3D</button>
        <button class="tag-btn" data-tag="open-world">Ochiq dunyo</button>
        <button class="tag-btn" data-tag="action">Aksion</button>
        <button class="tag-btn" data-tag="story">Hikoyali</button>
        <button class="tag-btn" data-tag="survival">Survival</button>
        <button class="tag-btn" data-tag="horror">Horror</button>
        <button class="tag-btn" data-tag="rpg">RPG</button>
      </div>
      <div class="filter-reset-row">
        <button id="resetFiltersBtn" class="reset-filter-btn" type="button">↻ Yangilash</button>
        <span id="activeFilterText" class="active-filter-label">Filtr: Barchasi</span>
      </div>
    </div>

    <div class="section-head">
      <h2 id="sectionTitle">Barcha o'yinlar</h2>
      <span id="gamesCount" class="count-badge">0 ta</span>
    </div>
    <div id="gamesGrid" class="games-grid"></div>
  </div>

  <div id="gameModal" class="modal-backdrop">
    <div class="modal-box" id="modalContent"></div>
  </div>

  <script>
    let allGames = [];
    let currentDisplayedGames = [];
    const selectedTags = new Set();
    let suggestTimer = null;
    let isDragging = false;
    let movedDuringDrag = false;

    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');
    const suggestionsDropdown = document.getElementById('suggestionsDropdown');
    const filterTagsContainer = document.getElementById('filterTags');
    const resetFiltersBtn = document.getElementById('resetFiltersBtn');
    const activeFilterText = document.getElementById('activeFilterText');
    const sectionTitle = document.getElementById('sectionTitle');
    const gamesCount = document.getElementById('gamesCount');
    const gamesGrid = document.getElementById('gamesGrid');
    const gameModal = document.getElementById('gameModal');
    const modalContent = document.getElementById('modalContent');

    async function init() {
      try {
        const res = await fetch('/api/games');
        allGames = await res.json();
        applyFilters();
      } catch (e) {
        gamesGrid.innerHTML = '<p style="color:#94a3b8;">O‘yinlarni yuklashda xatolik yuz berdi.</p>';
      }
    }

    function updateFilterButtonsUI() {
      const buttons = filterTagsContainer.querySelectorAll('.tag-btn');
      buttons.forEach(btn => {
        const tag = btn.dataset.tag;
        if (tag === 'all') {
          btn.classList.toggle('active', selectedTags.size === 0);
        } else {
          btn.classList.toggle('active', selectedTags.has(tag));
        }
      });

      activeFilterText.textContent = selectedTags.size === 0
        ? 'Filtr: Barchasi'
        : 'Filtr: ' + Array.from(selectedTags).join(', ');
    }

    async function applyFilters() {
      updateFilterButtonsUI();

      if (selectedTags.size === 0) {
        sectionTitle.textContent = "Barcha o'yinlar";
        renderGames(allGames);
        return;
      }

      const tagsParam = Array.from(selectedTags).join(',');
      sectionTitle.textContent = `Filtr bo‘yicha o‘yinlar (${tagsParam})`;
      gamesGrid.innerHTML = '<p style="color:#94a3b8; grid-column:1/-1;">O‘yinlar yuklanmoqda...</p>';

      try {
        const res = await fetch(`/api/filter?tags=${encodeURIComponent(tagsParam)}`);
        const filtered = await res.json();
        if (Array.isArray(filtered) && filtered.length > 0) {
          renderGames(filtered);
          return;
        }
      } catch (e) {}

      const fallback = allGames.filter(g => {
        const gTags = (g.tags || []).map(t => t.toLowerCase());
        return Array.from(selectedTags).some(t => gTags.includes(t.toLowerCase()));
      });
      renderGames(fallback);
    }

    function renderGames(list) {
      currentDisplayedGames = list;
      gamesCount.textContent = `${list.length} ta`;

      if (!list.length) {
        gamesGrid.innerHTML = '<p style="color:#94a3b8; grid-column:1/-1;">Mos o‘yin topilmadi.</p>';
        return;
      }

      gamesGrid.innerHTML = list.map((game, idx) => {
        const hasCover = game.cover && game.cover.trim() !== '';
        const thumbHtml = hasCover
          ? `<div class="game-thumb-wrap"><img src="${game.cover}" alt="${escapeHtml(game.title)}" loading="lazy" onerror="this.parentElement.style.display='none'"></div>`
          : '';

        const ratingHtml = game.rating && game.rating !== '—'
          ? `<span class="game-rating">★ ${escapeHtml(game.rating)}</span>`
          : '';

        return `
          <div class="game-card" data-index="${idx}">
            ${thumbHtml}
            <div class="game-card-body">
              <div class="game-card-title">${escapeHtml(game.title)}</div>
              <div class="game-card-meta">
                <span>${escapeHtml(game.size || "Steam'da ko'rish")}</span>
                ${ratingHtml}
              </div>
            </div>
          </div>
        `;
      }).join('');
    }

    function buildFallbackLinks(game) {
      const title = game.title || '';
      const encoded = encodeURIComponent(title);
      const slug = title.toLowerCase().replace(/[^a-z0-9\s-]/g, '').trim().replace(/\s+/g, '-');
      let steamUrl = `https://store.steampowered.com/search/?term=${encoded}`;
      if (game.steam_app_id) {
        steamUrl = `https://store.steampowered.com/app/${game.steam_app_id}/`;
      } else if (game.cover) {
        const m = game.cover.match(/\/apps\/(\d+)\//);
        if (m) steamUrl = `https://store.steampowered.com/app/${m[1]}/`;
      }
      return [
        { label: 'Steam', url: steamUrl },
        { label: 'FitGirl Repacks', url: `https://fitgirl-repacks.site/${slug}/` },
        { label: 'byXatab', url: `https://byxatab.com/index.php?do=search&subaction=search&story=${encoded}` }
      ];
    }

    async function openGameModal(baseGame) {
      renderModalContent(baseGame, true);
      gameModal.classList.add('open');

      try {
        const params = new URLSearchParams({
          title: baseGame.title || '',
          id: baseGame.id || '',
          app_id: baseGame.steam_app_id ? String(baseGame.steam_app_id) : ''
        });
        const res = await fetch(`/api/game-details?${params.toString()}`);
        const fullGame = await res.json();
        renderModalContent(fullGame, false);
      } catch (e) {
        renderModalContent(baseGame, false);
      }
    }

    function renderModalContent(game, isLoading) {
      const hasCover = game.cover && game.cover.trim() !== '';
      const coverHtml = hasCover
        ? `<img id="modalMainCover" class="modal-cover" src="${game.cover}" alt="${escapeHtml(game.title)}" onerror="this.style.display='none'">`
        : '';

      const shots = (game.screenshots || []).filter(s => s && s.trim() !== '').slice(0, 5);
      const shotsHtml = shots.length
        ? `<div class="screenshots-row">
            ${shots.map(src => `<img class="screenshot-item" src="${src}" alt="" onerror="this.style.display='none'" onclick="swapMainCover('${src}')">`).join('')}
           </div>`
        : (isLoading ? '<p style="color:#94a3b8; font-size:12px; margin-bottom:10px;">O‘yindan kadrlar va ma’lumotlar yuklanmoqda...</p>' : '');

      const ratingBadge = game.rating && game.rating !== '—' ? ` • Baho: <span style="color:#f59e0b;font-weight:700;">★ ${escapeHtml(game.rating)}</span>` : '';
      const minSpecs = game.min_specs || {};
      const maxSpecs = game.max_specs || {};
      const links = (game.links && game.links.length) ? game.links : buildFallbackLinks(game);

      const linksHtml = links.map(l => {
        const lbl = (l.label || '').toLowerCase();
        let cls = 'dl-btn';
        if (lbl.includes('fitgirl')) cls += ' fitgirl';
        else if (lbl.includes('xatab')) cls += ' xatab';
        return `<a class="${cls}" href="${l.url}" target="_blank" rel="noopener noreferrer">${escapeHtml(l.label)}</a>`;
      }).join('');

      modalContent.innerHTML = `
        <button class="modal-close" onclick="closeGameModal()">✕</button>
        ${coverHtml}
        ${shotsHtml}
        <h3 class="modal-title">${escapeHtml(game.title)}</h3>
        <div class="modal-sub">Chiqarilgan sana: ${escapeHtml(game.release_date || '—')} • Hajmi: ${escapeHtml(game.size || "Steam'ga qarang")}${ratingBadge}</div>
        <p class="modal-desc">${escapeHtml(game.description || '')}</p>
        <div class="specs-grid">
          <div class="spec-card">
            <h4>Minimal setup</h4>
            <div>CPU: ${escapeHtml(minSpecs.cpu || '—')}</div>
            <div>GPU: ${escapeHtml(minSpecs.gpu || '—')}</div>
            <div>RAM: ${escapeHtml(minSpecs.ram || '—')}</div>
          </div>
          <div class="spec-card">
            <h4>Tavsiya etilgan setup</h4>
            <div>CPU: ${escapeHtml(maxSpecs.cpu || '—')}</div>
            <div>GPU: ${escapeHtml(maxSpecs.gpu || '—')}</div>
            <div>RAM: ${escapeHtml(maxSpecs.ram || '—')}</div>
          </div>
        </div>
        <div class="links-title">To‘g‘ridan-to‘g‘ri o‘yin sahifasidan yuklab olish:</div>
        <div class="download-links">${linksHtml}</div>
      `;
    }

    function swapMainCover(src) {
      const mainImg = document.getElementById('modalMainCover');
      if (mainImg) {
        mainImg.src = src;
        mainImg.style.display = 'block';
      }
    }

    function closeGameModal() { gameModal.classList.remove('open'); }

    async function performSearch(queryText, chosenAppId = null) {
      const q = (queryText !== undefined ? queryText : searchInput.value).trim();
      suggestionsDropdown.classList.remove('open');

      if (!q) {
        applyFilters();
        return;
      }

      sectionTitle.textContent = `"${q}" bo‘yicha natija`;
      gamesGrid.innerHTML = '<p style="color:#94a3b8; grid-column:1/-1;">Qidirilmoqda...</p>';

      try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
        const results = await res.json();
        renderGames(results);
        if (results.length > 0 && (chosenAppId || results[0].title.toLowerCase() === q.toLowerCase())) {
          openGameModal(results[0]);
        }
      } catch (e) {
        gamesGrid.innerHTML = '<p style="color:#94a3b8; grid-column:1/-1;">Qidiruvda xatolik yuz berdi.</p>';
      }
    }

    searchInput.addEventListener('input', () => {
      clearTimeout(suggestTimer);
      const q = searchInput.value.trim();
      if (q.length < 2) {
        suggestionsDropdown.classList.remove('open');
        suggestionsDropdown.innerHTML = '';
        return;
      }

      suggestTimer = setTimeout(async () => {
        try {
          const res = await fetch(`/api/suggest?q=${encodeURIComponent(q)}`);
          const items = await res.json();
          if (!items.length) {
            suggestionsDropdown.classList.remove('open');
            return;
          }

          suggestionsDropdown.innerHTML = items.map(item => {
            const imgTag = item.cover
              ? `<img class="suggestion-thumb" src="${item.cover}" alt="" onerror="this.style.display='none'">`
              : '';
            return `
              <div class="suggestion-item" data-title="${escapeHtml(item.title)}" data-appid="${item.app_id || ''}">
                ${imgTag}
                <span class="suggestion-title">${escapeHtml(item.title)}</span>
              </div>
            `;
          }).join('');
          suggestionsDropdown.classList.add('open');
        } catch (e) {
          suggestionsDropdown.classList.remove('open');
        }
      }, 220);
    });

    suggestionsDropdown.addEventListener('click', (e) => {
      const item = e.target.closest('.suggestion-item');
      if (!item) return;
      const chosenTitle = item.dataset.title;
      const appId = item.dataset.appid || null;
      searchInput.value = chosenTitle;
      suggestionsDropdown.classList.remove('open');
      performSearch(chosenTitle, appId);
    });

    document.addEventListener('click', (e) => {
      if (!document.getElementById('searchWrapper').contains(e.target)) {
        suggestionsDropdown.classList.remove('open');
      }
    });

    searchBtn.addEventListener('click', () => performSearch());
    searchInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') performSearch();
    });

    filterTagsContainer.addEventListener('click', (e) => {
      const btn = e.target.closest('.tag-btn');
      if (!btn) return;
      const tag = btn.dataset.tag;

      if (tag === 'all') {
        selectedTags.clear();
      } else {
        selectedTags.add(tag);
      }
      applyFilters();
    });

    resetFiltersBtn.addEventListener('click', () => {
      selectedTags.clear();
      searchInput.value = '';
      suggestionsDropdown.classList.remove('open');
      applyFilters();
    });

    let startY = 0;
    let scrollStart = 0;

    gamesGrid.addEventListener('mousedown', (e) => {
      isDragging = true;
      movedDuringDrag = false;
      startY = e.pageY;
      scrollStart = window.scrollY;
      gamesGrid.classList.add('dragging');
    });

    window.addEventListener('mousemove', (e) => {
      if (!isDragging) return;
      const dy = e.pageY - startY;
      if (Math.abs(dy) > 5) {
        movedDuringDrag = true;
        window.scrollTo(0, scrollStart - dy);
      }
    });

    window.addEventListener('mouseup', () => {
      isDragging = false;
      gamesGrid.classList.remove('dragging');
    });

    gamesGrid.addEventListener('click', (e) => {
      if (movedDuringDrag) return;
      const card = e.target.closest('.game-card');
      if (!card) return;
      const idx = Number(card.dataset.index);
      if (currentDisplayedGames[idx]) {
        openGameModal(currentDisplayedGames[idx]);
      }
    });

    gameModal.addEventListener('click', (e) => {
      if (e.target === gameModal) closeGameModal();
    });

    function escapeHtml(str) {
      return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
    }

    init();
  </script>
</body>
</html>
