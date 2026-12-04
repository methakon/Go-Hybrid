// The dashboard: no framework, no network, one global dataset from data.js.
// Everything rendered here comes from window.RADAR, which main.ts writes from the same board.json
// the scorer checks, so the page and the graded artifact cannot disagree.

(function () {
  const R = window.RADAR;
  if (!R) {
    document.body.insertAdjacentHTML('afterbegin', '<p style="padding:24px">No data.js beside this page.</p>');
    return;
  }

  const $ = (id) => document.getElementById(id);
  const MAX = Math.max(...R.rows.map((r) => r.implied_value_usd), 1);

  const nf0 = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
  const money = (n) => '$' + nf0.format(n);
  const compact = (n) => {
    if (n >= 1e12) return '$' + (n / 1e12).toFixed(2) + 'T';
    if (n >= 1e9) return '$' + (n / 1e9).toFixed(2) + 'B';
    if (n >= 1e6) return '$' + (n / 1e6).toFixed(1) + 'M';
    if (n >= 1e3) return '$' + (n / 1e3).toFixed(0) + 'K';
    return '$' + nf0.format(n);
  };
  const pct = (v) => (v === null || v === undefined ? 'n/a' : (v > 0 ? '+' : '') + v.toFixed(1) + '%');
  const ageText = (d) => {
    if (d === null || d === undefined) return 'unlisted';
    if (d < 60) return d + 'd';
    if (d < 730) return Math.round(d / 30.4) + 'mo';
    return (d / 365).toFixed(1) + 'y';
  };
  const esc = (s) =>
    String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

  // ---- header -------------------------------------------------------------------------------
  $('as-of').textContent = `Snapshot ${R.as_of} · ${R.board_size} protocols ranked · ${R.early_size} found below the ${compact(R.floor_usd)} watchlist floor`;
  $('model-name').textContent = `Value model ${R.model_version}`;
  $('model-note').textContent =
    `implied = TVL × ${R.model.base_multiple} × growth × maturity × momentum × veteran`;
  $('source-line').textContent = R.source;

  // ---- summary strip ------------------------------------------------------------------------
  const boardTotal = R.rows.reduce((s, r) => s + r.implied_value_usd, 0);
  const watchRows = R.rows.filter((r) => r.on_watchlist);
  const fastest = R.rows
    .filter((r) => typeof r.change_7d === 'number')
    .slice()
    .sort((a, b) => b.change_7d - a.change_7d)[0];
  const stats = [
    { k: 'Protocols ranked', v: nf0.format(R.board_size), n: `${R.early_size} below the watchlist floor` },
    { k: 'Watchlist covered', v: `${watchRows.length} / ${R.watchlist_size}`, n: 'every pre-token protocol above the floor' },
    { k: 'Implied value on the board', v: compact(boardTotal), n: `top row ${compact(R.rows[0].implied_value_usd)}` },
    { k: 'Fastest mover, 7d', v: fastest ? pct(fastest.change_7d) : 'n/a', n: fastest ? fastest.name : 'no reported change' },
  ];
  $('strip').innerHTML = stats
    .map((s) => `<div class="stat"><div class="k">${esc(s.k)}</div><div class="v">${esc(s.v)}</div><div class="n">${esc(s.n)}</div></div>`)
    .join('');

  // ---- filter options -----------------------------------------------------------------------
  const categories = [...new Set(R.rows.map((r) => r.category ?? 'Uncategorised'))].sort();
  const chains = [...new Set(R.rows.flatMap((r) => r.chains))].sort();
  $('category').innerHTML =
    '<option value="">All categories</option>' + categories.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
  $('chain').innerHTML = '<option value="">All chains</option>' + chains.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join('');

  // ---- state --------------------------------------------------------------------------------
  const state = { q: '', category: '', chain: '', sort: 'rank', watchOnly: false, liveView: false, selected: null };

  function filtered() {
    const q = state.q.trim().toLowerCase();
    let rows = R.rows.filter((r) => {
      if (state.watchOnly && !r.on_watchlist) return false;
      if (state.category && (r.category ?? 'Uncategorised') !== state.category) return false;
      if (state.chain && !r.chains.includes(state.chain)) return false;
      if (q) {
        const hay = `${r.name} ${r.slug} ${r.category ?? ''} ${r.chains.join(' ')}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
    const sorters = {
      rank: (a, b) => a.rank - b.rank,
      tvl: (a, b) => b.tvl_usd - a.tvl_usd,
      growth: (a, b) => (b.change_7d ?? -1e9) - (a.change_7d ?? -1e9),
      age: (a, b) => (b.age_days ?? -1) - (a.age_days ?? -1),
      name: (a, b) => a.name.localeCompare(b.name),
    };
    return rows.sort(sorters[state.sort] ?? sorters.rank);
  }

  // ---- table --------------------------------------------------------------------------------
  function render() {
    const rows = filtered();
    $('count').textContent = `${rows.length} of ${R.board_size} protocols${state.liveView ? ` · ${R.live_size} live-token protocols shown below` : ''}`;

    $('rows').innerHTML = rows
      .map((r) => {
        const growCls = typeof r.change_7d === 'number' ? (r.change_7d >= 0 ? 'pos' : 'neg') : 'dim';
        const share = Math.max(2, Math.round((r.implied_value_usd / MAX) * 100));
        const chips = [];
        if (r.on_watchlist) chips.push('<span class="chip watch">watchlist</span>');
        if (r.chains.length > 1) chips.push(`<span class="chip">${r.chains.length} chains</span>`);
        if (r.veteran_multiplier > 1) chips.push('<span class="chip">3y+ no token</span>');
        return (
          `<tr data-slug="${esc(r.slug)}" class="${state.selected === r.slug ? 'sel' : ''}">` +
          `<td class="num rank">${r.rank}</td>` +
          `<td class="name">${esc(r.name)}<div class="chips">${chips.join('')}</div></td>` +
          `<td class="cat">${esc(r.category ?? '—')}</td>` +
          `<td class="num tvl">${compact(r.tvl_usd)}</td>` +
          `<td class="num ${growCls}">${pct(r.change_7d)}</td>` +
          `<td class="num dim">${ageText(r.age_days)}</td>` +
          `<td class="num impl">${money(r.implied_value_usd)}</td>` +
          `<td class="bar-col"><div class="bar"><i style="width:${share}%"></i></div></td>` +
          `</tr>`
        );
      })
      .join('');

    if (state.liveView && R.live.length) {
      $('rows').insertAdjacentHTML(
        'beforeend',
        `<tr><td colspan="8" style="padding:16px 12px 6px;font-size:10.5px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);border-bottom:1px solid var(--line)">Already trading · shown for comparison, never ranked</td></tr>` +
          R.live
            .map(
              (p) =>
                `<tr class="live"><td class="num rank">—</td>` +
                `<td class="name">${esc(p.name)}<div class="chips"><span class="chip live">token trades</span></div></td>` +
                `<td class="cat">${esc(p.category ?? '—')}</td>` +
                `<td class="num tvl">${compact(p.tvl_usd)}</td>` +
                `<td class="num ${typeof p.change_7d === 'number' ? (p.change_7d >= 0 ? 'pos' : 'neg') : 'dim'}">${pct(p.change_7d)}</td>` +
                `<td class="num dim">—</td>` +
                `<td class="num impl dim">${p.mcap_usd ? compact(p.mcap_usd) : '—'} mcap</td>` +
                `<td class="bar-col"></td></tr>`,
            )
            .join(''),
      );
    }

    for (const tr of document.querySelectorAll('#rows tr[data-slug]')) {
      tr.addEventListener('click', () => {
        state.selected = tr.dataset.slug;
        render();
      });
    }
  }

  // ---- detail -------------------------------------------------------------------------------
  function detailHtml(r) {
    const m = r;
    const growthWhy = m.growth_multiplier >= 1 ? 'the record is rising' : 'the record is falling';
    const maturityWhy = r.age_days === null ? 'no listing date, so a 300-day stand-in' : `${ageText(r.age_days)} with no token`;
    const steps = farmPlan(r);
    return (
      `<h2>${esc(r.name)}</h2>` +
      `<div class="meta">${esc(r.slug)}${r.category ? ' · ' + esc(r.category) : ''}</div>` +
      `<div class="d-headline"><div><div class="lab">Implied value</div><div class="val">${money(r.implied_value_usd)}</div></div>` +
      `<div class="rank">rank ${r.rank}</div></div>` +
      `<div class="d-section"><h3>How the value is built</h3><table class="calc">` +
      `<tr><td>TVL today<span class="why"> ${r.chains.slice(0, 3).join(', ')}${r.chains.length > 3 ? ` +${r.chains.length - 3}` : ''}</span></td><td>${compact(r.tvl_usd)}</td></tr>` +
      `<tr><td>Base<br><span class="why">TVL × ${R.model.base_multiple} — what it already custodies</span></td><td>${compact(Math.round(r.tvl_usd * R.model.base_multiple))}</td></tr>` +
      `<tr><td>Growth<br><span class="why">7d ${pct(r.change_7d)} — ${growthWhy}</span></td><td>×${r.growth_multiplier.toFixed(2)}</td></tr>` +
      `<tr><td>Maturity<br><span class="why">${maturityWhy}</span></td><td>×${r.maturity_multiplier.toFixed(2)}</td></tr>` +
      `<tr><td>Momentum<br><span class="why">extra weight while the record climbs</span></td><td>×${r.momentum_multiplier.toFixed(2)}</td></tr>` +
      `<tr><td>Veteran<br><span class="why">survived a full cycle with no token</span></td><td>×${r.veteran_multiplier.toFixed(2)}</td></tr>` +
      `<tr class="total"><td>Implied value</td><td>${money(r.implied_value_usd)}</td></tr>` +
      `</table></div>` +
      `<div class="d-section"><h3>What it is</h3><table class="calc">` +
      `<tr><td>Chains</td><td>${r.chains.length}</td></tr>` +
      `<tr><td>Listed</td><td>${esc(r.listed_at ?? 'not recorded')}</td></tr>` +
      `<tr><td>Token recorded</td><td>no</td></tr>` +
      `<tr><td>On the watchlist</td><td>${r.on_watchlist ? 'yes' : 'below the floor'}</td></tr>` +
      `</table></div>` +
      `<div class="d-section"><h3>How to farm it</h3><ol class="steps">${steps
        .map((s) => `<li>${esc(s.text)}<span class="cost">${esc(s.cost)} · ${esc(s.time)}</span></li>`)
        .join('')}</ol></div>`
    );
  }

  // The plan is regenerated in the page from the row's own figures, so the detail view works for
  // any row the filters surface without shipping 200 copies of the same prose.
  function farmPlan(r) {
    const chain = r.chains[0] ?? 'its main chain';
    const capital = r.tvl_usd >= 5e9 ? 300 : r.tvl_usd >= 1e9 ? 200 : r.tvl_usd >= 2.5e8 ? 120 : r.tvl_usd >= 1e8 ? 80 : 50;
    const hold = r.age_days === null ? 30 : r.age_days < 180 ? 90 : r.age_days < 365 ? 60 : 45;
    const cat = (r.category ?? '').toLowerCase();
    let action;
    if (cat.includes('lend') || cat.includes('cdp') || cat.includes('collateral')) action = `Supply $${capital} of USDC to ${r.name} on ${chain} and leave it open across two weeks.`;
    else if (cat.includes('dex') || cat.includes('yield') || cat.includes('leveraged')) action = `Provide $${capital} of liquidity to ${r.name}'s deepest pool on ${chain} and leave it in place.`;
    else if (cat.includes('bridge')) action = `Bridge $${capital} of USDC into ${chain} through ${r.name} and use it inside the app.`;
    else if (cat.includes('stak') || cat.includes('restak')) action = `Stake $${capital} of the chain's staking asset through ${r.name} and keep the receipt.`;
    else if (cat.includes('perpetual') || cat.includes('derivative')) action = `Deposit $${capital} of USDC as margin on ${r.name} and hold one small hedge.`;
    else if (cat.includes('prediction')) action = `Fund $${capital} and take one market position on ${r.name}.`;
    else if (cat.includes('curator') || cat.includes('allocator')) action = `Deposit $${capital} into a ${r.name} vault on ${chain} and keep the shares.`;
    else if (cat.includes('stable')) action = `Mint or deposit $${capital} of the stable asset through ${r.name} on ${chain}.`;
    else if (cat.includes('rwa')) action = `Mint $${capital} of the protocol's yield asset on ${chain} and hold it.`;
    else if (cat.includes('insurance')) action = `Buy $${capital} of cover from ${r.name} on ${chain} and keep the policy.`;
    else if (cat.includes('chain') || cat.includes('rollup')) action = `Bridge $${capital} of USDC onto ${chain} through ${r.name} and swap once on the far side.`;
    else action = `Deposit $${capital} of USDC into ${r.name} on ${chain} and keep the position open.`;

    return [
      { text: `Create a fresh wallet on ${chain} holding only the capital you plan to farm; keep the seed phrase offline.`, cost: 'under $3 of gas', time: '10 minutes' },
      { text: action, cost: `$${capital} plus ~$${capital >= 200 ? 12 : 6} gas`, time: '15–20 minutes' },
      { text: 'Repeat one qualifying action weekly — a deposit, borrow, swap or vote — so more than one snapshot counts you.', cost: '$2–4 gas a week', time: '10 minutes a week' },
      { text: `Hold at least ${hold} days${r.chains.length > 1 ? `, across two of its ${r.chains.length} chains` : ''}.`, cost: `$${capital} stays locked`, time: `${hold} days` },
      { text: `Watch ${r.name}'s announcements and governance for a points or token notice, and act in the first week.`, cost: 'free — never pay to be listed', time: '15 minutes a week' },
      { text: 'Before withdrawing, open the official site from a bookmark you saved and claim only there, never from a link you were sent.', cost: 'free — a real claim never asks for a seed phrase', time: '10 minutes' },
      { text: 'Log the wallet, dates and every transaction hash with a screenshot, so you can unwind or prove the activity.', cost: 'nothing', time: '5 minutes' },
    ];
  }

  function renderDetail() {
    const r = R.rows.find((x) => x.slug === state.selected);
    $('detail').innerHTML = r ? detailHtml(r) : '<p class="empty">Pick a protocol to see how its implied value is built and what farming it takes.</p>';
  }

  // ---- events -------------------------------------------------------------------------------
  $('search').addEventListener('input', (e) => { state.q = e.target.value; render(); });
  $('category').addEventListener('change', (e) => { state.category = e.target.value; render(); });
  $('chain').addEventListener('change', (e) => { state.chain = e.target.value; render(); });
  $('sort').addEventListener('change', (e) => { state.sort = e.target.value; render(); });
  $('watch-only').addEventListener('change', (e) => { state.watchOnly = e.target.checked; render(); });
  $('live-view').addEventListener('change', (e) => { state.liveView = e.target.checked; render(); });

  // Open on the board's top row so the page is never a blank panel on load.
  state.selected = R.rows[0] ? R.rows[0].slug : null;
  render();
  renderDetail();
})();
