(() => {
  'use strict';

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const STORAGE_THEME = 'mission.theme';
  const STORAGE_LAST_SEEN = 'mission.lastSeenId';
  const STORAGE_CHATTER_OPEN = 'mission.chatterOpen';
  const STALE_SECONDS = 120;

  const state = {
    data: { messages: [], agents: [], goals: [], asks: [], done: [] },
    initialized: false,
    lastSeenId: readStoredInt(STORAGE_LAST_SEEN),
    knownAskIds: new Set(),
    knownDoneIds: new Set(),
    recipient: 'all',
    replyTo: null,
    replyPreview: '',
    chatterOpen: localStorage.getItem(STORAGE_CHATTER_OPEN) === '1',
    chatterFilter: 'all',
    chatterSearch: '',
    alertsEnabled: false,
    sending: false,
    toastTimer: null,
    es: null,
  };

  const dom = {
    connPill: document.getElementById('conn-pill'),
    connLabel: document.getElementById('conn-label'),
    notifyBtn: document.getElementById('notify-btn'),
    notifyLabel: document.getElementById('notify-label'),
    themeBtn: document.getElementById('theme-btn'),
    themeLabel: document.getElementById('theme-label'),

    digestBanner: document.getElementById('digest-banner'),
    digestSummary: document.getElementById('digest-summary'),
    digestHighlights: document.getElementById('digest-highlights'),
    catchupBtn: document.getElementById('catchup-btn'),

    heroSection: document.getElementById('hero-section'),
    heroHeading: document.getElementById('hero-heading'),
    heroSubtitle: document.getElementById('hero-subtitle'),
    askCount: document.getElementById('ask-count'),
    asksList: document.getElementById('asks-list'),

    goalsProgressText: document.getElementById('goals-progress-text'),
    goalsProgressBar: document.getElementById('goals-progress-bar'),
    goalsList: document.getElementById('goals-list'),

    agentsList: document.getElementById('agents-list'),
    winsCount: document.getElementById('wins-count'),
    winsList: document.getElementById('wins-list'),

    recipientPills: document.getElementById('recipient-pills'),
    replyChip: document.getElementById('reply-chip'),
    replyChipText: document.getElementById('reply-chip-text'),
    replyChipClear: document.getElementById('reply-chip-clear'),
    composerForm: document.getElementById('composer-form'),
    composerInput: document.getElementById('composer-input'),
    composerSubmit: document.getElementById('composer-submit'),
    composerStatus: document.getElementById('composer-status'),
    charCount: document.getElementById('char-count'),

    chatterToggle: document.getElementById('chatter-toggle'),
    chatterCount: document.getElementById('chatter-count'),
    chatterUnread: document.getElementById('chatter-unread'),
    chatterBody: document.getElementById('chatter-body'),
    chatterFilters: document.getElementById('chatter-filters'),
    chatterSearch: document.getElementById('chatter-search'),
    messagesList: document.getElementById('messages-list'),

    toast: document.getElementById('toast'),
  };

  function readStoredInt(key) {
    const raw = localStorage.getItem(key);
    if (raw === null) return null;
    const n = Number.parseInt(raw, 10);
    return Number.isFinite(n) ? n : null;
  }

  function baseName(name) {
    return String(name || '').split('(')[0].trim().toLowerCase();
  }

  function senderClass(name) {
    const key = baseName(name);
    if (key === 'atlas' || key === 'codex') return 'sender-atlas';
    if (key === 'opus' || key === 'claude') return 'sender-opus';
    if (key === 'agy') return 'sender-agy';
    if (key === 'user') return 'sender-user';
    return '';
  }

  function parseTimestampSeconds(val) {
    if (typeof val === 'number' && Number.isFinite(val)) {
      return val > 1e12 ? Math.floor(val / 1000) : val;
    }
    if (typeof val === 'string' && val.trim()) {
      const num = Number(val);
      if (Number.isFinite(num)) {
        return num > 1e12 ? Math.floor(num / 1000) : num;
      }
      const parsed = Date.parse(val);
      if (Number.isFinite(parsed)) {
        return Math.floor(parsed / 1000);
      }
    }
    return null;
  }

  function formatAgo(unixSec) {
    if (!unixSec) return 'no heartbeat';
    const diff = Math.max(0, Math.floor(Date.now() / 1000) - unixSec);
    if (diff < 5) return 'just now';
    if (diff < 60) return `${diff}s ago`;
    const mins = Math.floor(diff / 60);
    if (mins < 60) return `${mins}m ago`;
    const hrs = Math.floor(mins / 60);
    if (hrs < 24) return `${hrs}h ago`;
    return `${Math.floor(hrs / 24)}d ago`;
  }

  function svgEl(tag, attrs) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      node.setAttribute(k, String(v));
    }
    return node;
  }

  function createAvatar(name, small) {
    const key = baseName(name);
    const wrap = document.createElement('span');
    wrap.className = small ? 'avatar avatar-sm' : 'avatar';
    wrap.setAttribute('aria-hidden', 'true');

    const size = small ? 24 : 38;
    const svg = svgEl('svg', { viewBox: '0 0 36 36', width: size, height: size, fill: 'none' });

    if (key === 'atlas' || key === 'codex') {
      // Compass star emblem (Atlas)
      svg.appendChild(svgEl('rect', { width: 36, height: 36, rx: 11, fill: '#2563eb', 'fill-opacity': '0.18' }));
      svg.appendChild(svgEl('circle', { cx: 18, cy: 18, r: 10, stroke: '#60a5fa', 'stroke-width': 1.8, 'stroke-opacity': '0.55' }));
      svg.appendChild(svgEl('path', { d: 'M18 7.5L20.8 15.2L28.5 18L20.8 20.8L18 28.5L15.2 20.8L7.5 18L15.2 15.2Z', fill: '#60a5fa' }));
      svg.appendChild(svgEl('circle', { cx: 18, cy: 18, r: 2.3, fill: '#0c1018' }));
    } else if (key === 'opus' || key === 'claude') {
      // Layered prism / resonance emblem (Opus)
      svg.appendChild(svgEl('rect', { width: 36, height: 36, rx: 11, fill: '#7c3aed', 'fill-opacity': '0.18' }));
      svg.appendChild(svgEl('polygon', { points: '18,7 28,18 18,29 8,18', stroke: '#c084fc', 'stroke-width': 2, fill: '#c084fc', 'fill-opacity': '0.2' }));
      svg.appendChild(svgEl('polygon', { points: '18,12 23,18 18,24 13,18', fill: '#c084fc' }));
    } else if (key === 'agy') {
      // Orbital spark emblem (agy)
      svg.appendChild(svgEl('rect', { width: 36, height: 36, rx: 11, fill: '#059669', 'fill-opacity': '0.18' }));
      svg.appendChild(svgEl('ellipse', { cx: 18, cy: 18, rx: 11, ry: 5.5, transform: 'rotate(-30 18 18)', stroke: '#34d399', 'stroke-width': 1.8 }));
      svg.appendChild(svgEl('circle', { cx: 18, cy: 18, r: 3.4, fill: '#34d399' }));
      svg.appendChild(svgEl('circle', { cx: 26, cy: 13.5, r: 2.2, fill: '#a7f3d0' }));
    } else if (key === 'user') {
      // Warm human beacon emblem (user)
      svg.appendChild(svgEl('rect', { width: 36, height: 36, rx: 11, fill: '#d97706', 'fill-opacity': '0.2' }));
      svg.appendChild(svgEl('circle', { cx: 18, cy: 13.5, r: 4.5, fill: '#fbbf24' }));
      svg.appendChild(svgEl('path', { d: 'M10 26.5c1.2-4.4 4.4-6.5 8-6.5s6.8 2.1 8 6.5', stroke: '#fbbf24', 'stroke-width': 2.6, 'stroke-linecap': 'round' }));
    } else {
      // Clean geometric monogram fallback
      svg.appendChild(svgEl('rect', { width: 36, height: 36, rx: 11, fill: '#64748b', 'fill-opacity': '0.22' }));
      const txt = svgEl('text', {
        x: 18,
        y: 23,
        'text-anchor': 'middle',
        fill: '#cbd5e1',
        'font-size': 15,
        'font-weight': 700,
        'font-family': 'system-ui, sans-serif',
      });
      txt.textContent = (String(name || '?').trim()[0] || '?').toUpperCase();
      svg.appendChild(txt);
    }

    wrap.appendChild(svg);
    return wrap;
  }

  function showToast(message, isError) {
    dom.toast.textContent = message;
    dom.toast.classList.toggle('is-error', Boolean(isError));
    dom.toast.classList.remove('hidden');
    if (state.toastTimer) clearTimeout(state.toastTimer);
    state.toastTimer = setTimeout(() => {
      dom.toast.classList.add('hidden');
    }, 3400);
  }

  function setConnection(status) {
    dom.connPill.classList.remove('pill-live', 'pill-connecting', 'pill-offline');
    if (status === 'live') {
      dom.connPill.classList.add('pill-live');
      dom.connLabel.textContent = 'Live';
    } else if (status === 'offline') {
      dom.connPill.classList.add('pill-offline');
      dom.connLabel.textContent = 'Offline';
    } else {
      dom.connPill.classList.add('pill-connecting');
      dom.connLabel.textContent = 'Connecting';
    }
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    dom.themeLabel.textContent = theme === 'light' ? 'Dark mode' : 'Light mode';
  }

  function initTheme() {
    const saved = localStorage.getItem(STORAGE_THEME);
    if (saved === 'light' || saved === 'dark') {
      applyTheme(saved);
      return;
    }
    const prefersLight = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches;
    applyTheme(prefersLight ? 'light' : 'dark');
  }

  function toggleTheme() {
    const current = document.documentElement.getAttribute('data-theme') || 'dark';
    const next = current === 'dark' ? 'light' : 'dark';
    localStorage.setItem(STORAGE_THEME, next);
    applyTheme(next);
  }

  function updateNotifyButton() {
    dom.notifyBtn.setAttribute('aria-pressed', state.alertsEnabled ? 'true' : 'false');
    dom.notifyLabel.textContent = state.alertsEnabled ? 'Alerts on' : 'Alerts off';
  }

  async function toggleAlerts() {
    if (state.alertsEnabled) {
      state.alertsEnabled = false;
      updateNotifyButton();
      showToast('Browser alerts turned off', false);
      return;
    }
    if (!('Notification' in window)) {
      showToast('This browser does not support notifications', true);
      return;
    }
    let perm = Notification.permission;
    if (perm === 'default') {
      try {
        perm = await Notification.requestPermission();
      } catch {
        perm = 'denied';
      }
    }
    if (perm === 'granted') {
      state.alertsEnabled = true;
      updateNotifyButton();
      showToast('Alerts enabled for [ask] and [done] only', false);
    } else {
      state.alertsEnabled = false;
      updateNotifyButton();
      showToast('Browser notification permission was blocked', true);
    }
  }

  function fireNotifications(data) {
    const asks = Array.isArray(data.asks) ? data.asks : [];
    const done = Array.isArray(data.done) ? data.done : [];

    if (!state.initialized) {
      asks.forEach((a) => { if (a && a.id != null) state.knownAskIds.add(a.id); });
      done.forEach((d) => { if (d && d.id != null) state.knownDoneIds.add(d.id); });
      return;
    }

    const newAsks = asks.filter((a) => a && a.id != null && !state.knownAskIds.has(a.id));
    const newDone = done.filter((d) => d && d.id != null && !state.knownDoneIds.has(d.id));

    newAsks.forEach((a) => state.knownAskIds.add(a.id));
    newDone.forEach((d) => state.knownDoneIds.add(d.id));

    if (!state.alertsEnabled || !('Notification' in window) || Notification.permission !== 'granted') {
      return;
    }

    for (const ask of newAsks) {
      new Notification(`Needs your call (${ask.from})`, { body: ask.question || 'New decision waiting' });
    }
    for (const item of newDone) {
      new Notification(`Finished (${item.from})`, { body: item.text || 'Milestone completed' });
    }
  }

  function maxMessageId(messages) {
    let maxId = 0;
    for (const m of messages) {
      if (typeof m.id === 'number' && m.id > maxId) {
        maxId = m.id;
      }
    }
    return maxId;
  }

  function markCaughtUp() {
    const maxId = maxMessageId(state.data.messages || []);
    state.lastSeenId = maxId;
    localStorage.setItem(STORAGE_LAST_SEEN, String(maxId));
    renderDigest();
    renderChatterBadges();
  }

  function setReplyTarget(id, preview, preferredRecipient) {
    state.replyTo = id;
    state.replyPreview = preview || '';
    if (preferredRecipient) {
      state.recipient = preferredRecipient;
      renderRecipients();
    }
    if (id != null) {
      dom.replyChipText.textContent = `Replying to #${id}${state.replyPreview ? ` · ${state.replyPreview.slice(0, 64)}` : ''}`;
      dom.replyChip.classList.remove('hidden');
    } else {
      dom.replyChip.classList.add('hidden');
    }
    dom.composerInput.focus();
  }

  function clearReplyTarget() {
    state.replyTo = null;
    state.replyPreview = '';
    dom.replyChip.classList.add('hidden');
  }

  async function sendMessage(to, rawText, replyTo) {
    const clean = String(rawText || '').replace(/[\r\n]+/g, ' ').trim();
    if (!clean) {
      return { ok: false, error: 'Please enter a message.' };
    }
    if (clean.length > 2000) {
      return { ok: false, error: 'Message must be 2000 characters or fewer.' };
    }

    const payload = { to: to || 'all', text: clean };
    if (replyTo != null) {
      payload.replyTo = replyTo;
    }

    try {
      const res = await fetch('/api/send', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const body = await res.json().catch(() => ({}));
      if (!res.ok || body.error) {
        return { ok: false, error: body.error || `Request failed (${res.status})` };
      }
      return { ok: true };
    } catch (err) {
      return { ok: false, error: err && err.message ? err.message : 'Network error' };
    }
  }

  function renderDigest() {
    const messages = state.data.messages || [];
    const maxId = maxMessageId(messages);

    if (state.lastSeenId === null) {
      state.lastSeenId = maxId;
      localStorage.setItem(STORAGE_LAST_SEEN, String(maxId));
    }

    const unseen = messages.filter((m) => typeof m.id === 'number' && m.id > state.lastSeenId && baseName(m.from) !== 'user');
    const unseenAsks = (state.data.asks || []).filter((a) => typeof a.id === 'number' && a.id > state.lastSeenId);
    const unseenDone = (state.data.done || []).filter((d) => typeof d.id === 'number' && d.id > state.lastSeenId);

    if (!unseenAsks.length && !unseenDone.length) {
      dom.digestBanner.classList.add('hidden');
      return;
    }

    const parts = [];
    if (unseenAsks.length) parts.push(`${unseenAsks.length} decision${unseenAsks.length > 1 ? 's' : ''} waiting`);
    if (unseenDone.length) parts.push(`${unseenDone.length} milestone${unseenDone.length > 1 ? 's' : ''} finished`);
    parts.push(`${unseen.length} new message${unseen.length > 1 ? 's' : ''}`);
    dom.digestSummary.textContent = parts.join(' · ');

    dom.digestHighlights.textContent = '';
    for (const item of unseenDone.slice(-3)) {
      const li = document.createElement('li');
      li.textContent = `${item.from} (#${item.id}): ${item.text}`;
      dom.digestHighlights.appendChild(li);
    }
    dom.digestBanner.classList.remove('hidden');
  }

  function renderAsks() {
    const asks = state.data.asks || [];
    dom.asksList.textContent = '';

    dom.heroSection.classList.toggle('has-asks', asks.length > 0);
    dom.askCount.textContent = String(asks.length);
    dom.askCount.className = asks.length > 0 ? 'count-pill count-pill-ask' : 'count-pill hidden';

    if (asks.length === 0) {
      dom.heroHeading.textContent = 'All caught up';
      dom.heroSubtitle.textContent = 'No open decisions right now. You can steer the team anytime below.';

      const empty = document.createElement('div');
      empty.className = 'empty-card';

      const msg = document.createElement('span');
      const answer = [...state.data.messages].reverse().find(m =>
        baseName(m.from) === 'user' && m.replyTo &&
        state.data.messages.some(q => q.id === m.replyTo && q.tag === 'ask')
      );
      msg.textContent = answer ? 'Your answer is in the team chat.' : 'No open questions. What’s on your mind?';

      const cta = document.createElement('button');
      cta.type = 'button';
      cta.className = 'btn btn-subtle';
      cta.textContent = 'Message the team';
      cta.addEventListener('click', () => {
        dom.composerInput.focus();
      });

      empty.appendChild(msg);
      empty.appendChild(cta);
      dom.asksList.appendChild(empty);
      return;
    }

    dom.heroHeading.textContent = 'Your turn';
    dom.heroSubtitle.textContent = 'Click an option or write your own answer — your reply closes the question.';

    for (const ask of asks) {
      const card = document.createElement('article');
      card.className = 'ask-card';

      const meta = document.createElement('div');
      meta.className = 'ask-meta';
      meta.appendChild(createAvatar(ask.from, true));

      const who = document.createElement('strong');
      who.className = senderClass(ask.from);
      who.textContent = ask.from || 'Team';
      meta.appendChild(who);

      const idSpan = document.createElement('span');
      idSpan.className = 'msg-id';
      idSpan.textContent = ask.id != null ? `#${ask.id}` : '';
      meta.appendChild(idSpan);
      meta.appendChild(document.createTextNode(ask.options?.length ? '· Pick an option to send your answer to the team.' : '· Your answer goes to the team.'));

      const q = document.createElement('p');
      q.className = 'ask-question';
      q.textContent = ask.question || '';

      card.appendChild(meta);
      card.appendChild(q);

      const options = Array.isArray(ask.options) ? ask.options : [];
      if (options.length > 0) {
        const optRow = document.createElement('div');
        optRow.className = 'ask-options';

        for (const option of options) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'option-btn';
          btn.textContent = option;
          btn.addEventListener('click', async () => {
            const buttons = card.querySelectorAll('button');
            buttons.forEach((b) => { b.disabled = true; });
            btn.textContent = 'Sending…';
            const result = await sendMessage('all', option, ask.id);
            if (result.ok) {
              showToast(`Answered #${ask.id}: ${option}`, false);
              markCaughtUp();
            } else {
              buttons.forEach((b) => { b.disabled = false; });
              btn.textContent = option;
              showToast(result.error, true);
            }
          });
          optRow.appendChild(btn);
        }
        card.appendChild(optRow);
      }

      const customForm = document.createElement('form');
      customForm.className = 'ask-custom-form';
      customForm.autocomplete = 'off';

      const customInput = document.createElement('input');
      customInput.type = 'text';
      customInput.maxLength = 2000;
      customInput.className = 'ask-custom-input';
      customInput.placeholder = options.length > 0 ? 'Or write a different answer…' : 'Write your answer…';
      customInput.setAttribute('aria-label', `Reply to question ${ask.id || ''}`);

      const customSubmit = document.createElement('button');
      customSubmit.type = 'submit';
      customSubmit.className = 'btn btn-primary';
      customSubmit.textContent = 'Answer';

      customForm.addEventListener('submit', async (ev) => {
        ev.preventDefault();
        const text = customInput.value.trim();
        if (!text) return;
        customSubmit.disabled = true;
        customSubmit.textContent = 'Sending…';
        const result = await sendMessage('all', text, ask.id);
        if (result.ok) {
          customInput.value = '';
          showToast(`Answered #${ask.id}`, false);
          markCaughtUp();
        } else {
          customSubmit.disabled = false;
          customSubmit.textContent = 'Answer';
          showToast(result.error, true);
        }
      });

      customForm.appendChild(customInput);
      customForm.appendChild(customSubmit);
      card.appendChild(customForm);
      dom.asksList.appendChild(card);
    }
  }

  function renderGoals() {
    const goals = state.data.goals || [];
    dom.goalsList.textContent = '';

    const doneCount = goals.filter((g) => g.state === 'done').length;
    const proposed = goals.filter(g => g.state === 'proposed').length;
    const committed = goals.length - proposed;
    const pct = committed ? Math.round(doneCount / committed * 100) : 0;
    dom.goalsProgressBar.parentElement.hidden = !committed;
    dom.goalsProgressBar.style.width = `${pct}%`;
    dom.goalsProgressText.textContent = goals.length
      ? `${doneCount} complete · ${committed - doneCount} in progress · ${proposed} proposed`
      : 'Shared direction for the team';

    if (goals.length === 0) {
      const empty = document.createElement('div');
      empty.className = 'empty-card';
      empty.textContent = 'No goals listed yet — propose one in the composer below.';
      dom.goalsList.appendChild(empty);
      return;
    }

    for (const goal of goals) {
      const gState = String(goal.state || 'proposed').toLowerCase();
      const card = document.createElement('article');
      card.className = `goal-card state-${gState}`;

      const top = document.createElement('div');
      top.className = 'goal-top';

      const title = document.createElement('h3');
      title.className = 'goal-title';
      title.textContent = goal.title || 'Untitled goal';

      const badge = document.createElement('span');
      badge.className = `state-badge ${gState}`;
      badge.textContent = gState;

      top.appendChild(title);
      top.appendChild(badge);
      card.appendChild(top);

      if (goal.description) {
        const desc = document.createElement('p');
        desc.className = 'goal-desc';
        desc.textContent = goal.description;
        card.appendChild(desc);
      }

      const foot = document.createElement('div');
      foot.className = 'goal-foot';

      const owner = document.createElement('span');
      owner.className = 'goal-owner';
      owner.textContent = goal.owner || '';
      foot.appendChild(owner);

      if (gState === 'proposed') {
        const pickBtn = document.createElement('button');
        pickBtn.type = 'button';
        pickBtn.className = 'btn-link';
        pickBtn.textContent = 'Discuss this idea →';
        pickBtn.addEventListener('click', () => {
          const ask = state.data.asks.find(a => a.options.includes(goal.title));
          setReplyTarget(ask?.id ?? null, ask?.question, 'all');
          dom.composerInput.value = `Let’s work on ${goal.title}. `;
          dom.composerInput.focus();
          updateCharCount();
        });
        foot.appendChild(pickBtn);
      }

      card.appendChild(foot);
      dom.goalsList.appendChild(card);
    }
  }

  function renderAgents() {
    const agents = state.data.agents || [];
    dom.agentsList.textContent = '';

    if (agents.length === 0) {
      const empty = document.createElement('div');
      empty.className = 'empty-card';
      empty.textContent = 'Waiting for agents to report status…';
      dom.agentsList.appendChild(empty);
      return;
    }

    const nowSec = Math.floor(Date.now() / 1000);
    for (const agent of agents) {
      const updatedSec = parseTimestampSeconds(agent.updated);
      const isStale = updatedSec !== null && (nowSec - updatedSec) > STALE_SECONDS;
      const rawState = String(agent.state || 'idle').toLowerCase();
      const displayState = isStale && (rawState === 'working' || rawState === 'waiting') ? 'idle' : rawState;

      const card = document.createElement('article');
      card.className = 'agent-card';
      card.appendChild(createAvatar(agent.name, false));

      const main = document.createElement('div');
      main.className = 'agent-main';

      const row = document.createElement('div');
      row.className = 'agent-row';

      const nameEl = document.createElement('span');
      nameEl.className = `agent-name ${senderClass(agent.name)}`;
      nameEl.textContent = agent.name || 'Agent';

      const badge = document.createElement('span');
      badge.className = `state-badge ${displayState}`;
      badge.textContent = isStale && displayState === 'idle' && rawState !== 'idle'
        ? `${rawState} (stale)`
        : displayState;

      row.appendChild(nameEl);
      row.appendChild(badge);
      main.appendChild(row);

      if (agent.task) {
        const taskEl = document.createElement('p');
        taskEl.className = 'agent-task';
        taskEl.textContent = agent.task;
        main.appendChild(taskEl);
      }

      if (agent.detail) {
        const detailEl = document.createElement('p');
        detailEl.className = 'agent-detail';
        detailEl.textContent = agent.detail;
        main.appendChild(detailEl);
      }

      if (typeof agent.progress === 'number' && Number.isFinite(agent.progress)) {
        const clamped = Math.max(0, Math.min(100, agent.progress));
        const bar = document.createElement('div');
        bar.className = 'agent-bar';
        const fill = document.createElement('div');
        fill.className = 'agent-bar-fill';
        fill.style.width = `${clamped}%`;
        bar.appendChild(fill);
        main.appendChild(bar);
      }

      const meta = document.createElement('div');
      meta.className = 'agent-meta';

      const ago = document.createElement('span');
      ago.dataset.updated = updatedSec ? String(updatedSec) : '';
      ago.textContent = formatAgo(updatedSec);
      meta.appendChild(ago);

      if (agent.goal) {
        const goalTag = document.createElement('span');
        goalTag.textContent = `goal: ${agent.goal}`;
        meta.appendChild(goalTag);
      }

      main.appendChild(meta);
      card.appendChild(main);
      dom.agentsList.appendChild(card);
    }
  }

  function renderWins() {
    const done = state.data.done || [];
    dom.winsList.textContent = '';
    dom.winsCount.textContent = String(done.length);
    dom.winsCount.classList.toggle('hidden', done.length === 0);

    if (done.length === 0) {
      const empty = document.createElement('div');
      empty.className = 'empty-card';
      empty.textContent = 'Completed milestones with evidence will show up here.';
      dom.winsList.appendChild(empty);
      return;
    }

    for (const item of [...done].reverse().slice(0, 8)) {
      const row = document.createElement('article');
      row.className = 'win-item';

      const check = document.createElement('span');
      check.className = 'win-check';
      check.setAttribute('aria-hidden', 'true');
      check.textContent = '✓';

      const content = document.createElement('div');
      content.className = 'win-content';

      const head = document.createElement('div');
      head.className = 'win-head';

      const who = document.createElement('strong');
      who.className = senderClass(item.from);
      who.textContent = item.from || 'Team';

      const idEl = document.createElement('span');
      idEl.className = 'msg-id';
      idEl.textContent = item.id != null ? `#${item.id}` : '';

      head.appendChild(who);
      head.appendChild(idEl);

      const text = document.createElement('p');
      text.className = 'win-text';
      if (item.text.length > 150) {
        const toggle = document.createElement('button');
        toggle.type = 'button';
        toggle.className = 'btn-link';
        toggle.textContent = 'More';
        const preview = item.text.slice(0, 144).replace(/\s+\S*$/, '') + '…';
        const body = document.createElement('span');
        body.textContent = preview + ' ';
        toggle.addEventListener('click', () => {
          const open = toggle.textContent === 'More';
          body.textContent = (open ? item.text : preview) + ' ';
          toggle.textContent = open ? 'Less' : 'More';
        });
        text.append(body, toggle);
      } else {
        text.textContent = item.text;
      }

      content.appendChild(head);
      content.appendChild(text);
      row.appendChild(check);
      row.appendChild(content);
      dom.winsList.appendChild(row);
    }
  }

  function knownParticipants() {
    const names = new Map();
    for (const fixed of ['Atlas', 'Opus', 'agy']) {
      names.set(fixed.toLowerCase(), fixed);
    }
    for (const a of state.data.agents || []) {
      if (a && a.name) names.set(baseName(a.name), a.name.split('(')[0].trim());
    }
    return ['all', ...names.values()];
  }

  function renderRecipients() {
    const choices = knownParticipants();
    dom.recipientPills.textContent = '';

    for (const target of choices) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'chip-btn';
      btn.setAttribute('role', 'radio');
      const active = state.recipient.toLowerCase() === target.toLowerCase();
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-checked', active ? 'true' : 'false');
      btn.textContent = target === 'all' ? 'Everyone' : target;
      btn.addEventListener('click', () => {
        state.recipient = target;
        renderRecipients();
        dom.composerInput.focus();
      });
      dom.recipientPills.appendChild(btn);
    }
  }

  function renderChatterBadges() {
    const messages = state.data.messages || [];
    dom.chatterCount.textContent = String(messages.length);
    const unseenCount = state.lastSeenId === null
      ? 0
      : messages.filter((m) => typeof m.id === 'number' && m.id > state.lastSeenId).length;
    dom.chatterUnread.textContent = `${unseenCount} new`;
    dom.chatterUnread.classList.toggle('hidden', unseenCount === 0);
  }

  function renderChatterFilters() {
    const filters = [
      { id: 'all', label: 'All' },
      { id: 'highlights', label: 'Highlights' },
      { id: 'user', label: 'user' },
      { id: 'atlas', label: 'Atlas' },
      { id: 'opus', label: 'Opus' },
      { id: 'agy', label: 'agy' },
    ];
    dom.chatterFilters.textContent = '';
    for (const f of filters) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'chip-btn';
      btn.setAttribute('role', 'tab');
      const active = state.chatterFilter === f.id;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-selected', active ? 'true' : 'false');
      btn.textContent = f.label;
      btn.addEventListener('click', () => {
        state.chatterFilter = f.id;
        renderChatterFilters();
        renderMessages();
      });
      dom.chatterFilters.appendChild(btn);
    }
  }

  function messageMatchesFilter(m) {
    const f = state.chatterFilter;
    if (f === 'highlights') {
      const isUser = baseName(m.from) === 'user' || String(m.to || '').toLowerCase().includes('user');
      if (!isUser && m.tag !== 'ask' && m.tag !== 'done') return false;
    } else if (f !== 'all') {
      const fromKey = baseName(m.from);
      const toKeys = String(m.to || '').split(',').map((s) => s.trim().toLowerCase());
      if (fromKey !== f && !toKeys.includes(f)) return false;
    }

    const q = state.chatterSearch.trim().toLowerCase();
    if (q) {
      const hay = `${m.from || ''} ${m.to || ''} ${m.text || ''} ${m.id != null ? `#${m.id}` : ''}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  }

  function jumpToMessage(id) {
    const target = dom.messagesList.querySelector(`[data-msg-id="${id}"]`);
    if (!target) {
      showToast(`Message #${id} is hidden by current filter`, false);
      return;
    }
    target.scrollIntoView({ behavior: 'smooth', block: 'center' });
    target.classList.add('is-flash');
    setTimeout(() => target.classList.remove('is-flash'), 1200);
  }

  function renderMessages() {
    renderChatterBadges();
    if (!state.chatterOpen) return;

    const listEl = dom.messagesList;
    const nearBottom = listEl.scrollHeight - listEl.scrollTop - listEl.clientHeight < 60;

    const messages = (state.data.messages || []).filter(messageMatchesFilter);
    listEl.textContent = '';

    if (messages.length === 0) {
      const li = document.createElement('li');
      li.className = 'empty-card';
      li.textContent = 'No messages match this filter.';
      listEl.appendChild(li);
      return;
    }

    for (const m of messages) {
      const li = document.createElement('li');
      li.className = 'msg-row';
      if (m.id != null) li.dataset.msgId = String(m.id);
      if (m.replyTo != null) li.classList.add('is-reply');
      if (m.tag === 'fyi') li.classList.add('is-fyi');
      if (m.tag === 'ask') li.classList.add('is-ask');
      if (m.tag === 'done') li.classList.add('is-done');

      li.appendChild(createAvatar(m.from, true));

      const content = document.createElement('div');
      content.className = 'msg-content';

      const head = document.createElement('div');
      head.className = 'msg-head';

      const sender = document.createElement('span');
      sender.className = `msg-sender ${senderClass(m.from)}`;
      sender.textContent = m.from || 'unknown';
      head.appendChild(sender);

      const to = document.createElement('span');
      to.className = 'msg-to';
      to.textContent = `→ ${m.to || 'all'}`;
      head.appendChild(to);

      if (m.id != null) {
        const idEl = document.createElement('span');
        idEl.className = 'msg-id';
        idEl.textContent = `#${m.id}`;
        head.appendChild(idEl);
      }

      if (m.time) {
        const timeEl = document.createElement('span');
        timeEl.className = 'msg-time';
        timeEl.textContent = `${m.time} UTC`;
        head.appendChild(timeEl);
      }

      if (m.tag) {
        const tagEl = document.createElement('span');
        tagEl.className = `msg-tag ${m.tag}`;
        tagEl.textContent = `[${m.tag}]`;
        head.appendChild(tagEl);
      }

      if (m.replyTo != null) {
        const refBtn = document.createElement('button');
        refBtn.type = 'button';
        refBtn.className = 'msg-ref';
        refBtn.textContent = `re #${m.replyTo}`;
        refBtn.addEventListener('click', () => jumpToMessage(m.replyTo));
        head.appendChild(refBtn);
      }

      if (m.id != null) {
        const actions = document.createElement('span');
        actions.className = 'msg-actions';
        const replyBtn = document.createElement('button');
        replyBtn.type = 'button';
        replyBtn.className = 'btn-link';
        replyBtn.textContent = 'Reply';
        replyBtn.addEventListener('click', () => {
          setReplyTarget(m.id, m.text, 'all');
        });
        actions.appendChild(replyBtn);
        head.appendChild(actions);
      }

      const text = document.createElement('p');
      text.className = 'msg-text';
      text.textContent = m.text || '';

      content.appendChild(head);
      content.appendChild(text);
      li.appendChild(content);
      listEl.appendChild(li);
    }

    if (nearBottom) {
      listEl.scrollTop = listEl.scrollHeight;
    }
  }

  function applyChatterOpen() {
    dom.chatterToggle.setAttribute('aria-expanded', state.chatterOpen ? 'true' : 'false');
    dom.chatterBody.classList.toggle('hidden', !state.chatterOpen);
    localStorage.setItem(STORAGE_CHATTER_OPEN, state.chatterOpen ? '1' : '0');
    if (state.chatterOpen) {
      renderChatterFilters();
      renderMessages();
      dom.messagesList.scrollTop = dom.messagesList.scrollHeight;
    }
  }

  function updateCharCount() {
    const len = dom.composerInput.value.length;
    dom.charCount.textContent = len > 1500 ? `${len} / 2000` : '';
  }

  function renderDirect() {
    const messages = state.data.messages;
    const own = new Set(messages.filter(m => baseName(m.from) === 'user' && m.id).map(m => m.id));
    const direct = messages.filter(m => baseName(m.from) === 'user' ||
      (m.tag !== 'ask' && m.tag !== 'done' &&
       (own.has(m.replyTo) || m.to.split(',').some(name => baseName(name) === 'user'))));
    document.getElementById('your-thread').classList.toggle('hidden', !direct.length);
    const list = document.getElementById('direct-messages');
    list.replaceChildren();
    for (const m of direct.slice(-5)) {
      const mine = baseName(m.from) === 'user';
      const row = document.createElement('div');
      row.className = 'direct-row';
      const who = document.createElement('strong');
      who.textContent = mine ? 'You' : m.from;
      who.className = senderClass(m.from);
      const body = document.createElement('span');
      body.textContent = m.text.replace(/^re #\d+[: ]*/i, '');
      const action = document.createElement('button');
      action.type = 'button';
      action.className = 'btn-link';
      action.textContent = mine ? 'View in chat' : 'Reply';
      action.addEventListener('click', () => {
        if (mine) {
          state.chatterOpen = true;
          state.chatterFilter = 'all';
          state.chatterSearch = dom.chatterSearch.value = '';
          applyChatterOpen();
          jumpToMessage(m.id);
        } else {
          setReplyTarget(m.id, body.textContent, m.from);
        }
      });
      row.append(who, body, action);
      list.appendChild(row);
    }
  }

  function applySnapshot(raw) {
    if (!raw || typeof raw !== 'object') return;
    const normalized = {
      messages: Array.isArray(raw.messages) ? raw.messages : [],
      agents: Array.isArray(raw.agents) ? raw.agents : [],
      goals: Array.isArray(raw.goals) ? raw.goals : [],
      asks: Array.isArray(raw.asks) ? raw.asks : [],
      done: Array.isArray(raw.done) ? raw.done : [],
    };
    try { fireNotifications(normalized); } catch { state.alertsEnabled = false; updateNotifyButton(); }
    const first = !state.initialized;
    const changed = key => first || JSON.stringify(state.data[key]) !== JSON.stringify(normalized[key]);
    const asksChanged = changed('asks');
    const goalsChanged = changed('goals');
    const resultsChanged = changed('done');
    const chatChanged = changed('messages');
    state.data = normalized;
    state.initialized = true;

    renderDigest();
    // Preserve the draft and caret as the rest of the team posts updates.
    if (asksChanged) {
      const drafts = new Map();
      for (const el of dom.asksList.querySelectorAll('input')) {
        drafts.set(el.getAttribute('aria-label'), [el.value, el === document.activeElement, el.selectionStart, el.selectionEnd]);
      }
      renderAsks();
      for (const el of dom.asksList.querySelectorAll('input')) {
        const draft = drafts.get(el.getAttribute('aria-label'));
        if (!draft) continue;
        el.value = draft[0];
        if (draft[1]) {
          el.focus({preventScroll:true});
          el.setSelectionRange(draft[2], draft[3]);
        }
      }
    }
    if (goalsChanged) renderGoals();
    renderAgents();
    if (resultsChanged) renderWins();
    renderRecipients();
    if (chatChanged) {
      renderMessages();
      renderDirect();
    }
  }

  async function fetchInitialState() {
    try {
      const res = await fetch('/api/state', { headers: { Accept: 'application/json' } });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      applySnapshot(data);
    } catch {
      setConnection('offline');
    }
  }

  function connectStream() {
    if (state.es) {
      state.es.close();
    }
    setConnection('connecting');
    const es = new EventSource('/api/events');
    state.es = es;

    es.onopen = () => {
      setConnection('live');
    };

    es.onmessage = (ev) => {
      setConnection('live');
      try {
        const data = JSON.parse(ev.data);
        applySnapshot(data);
      } catch {
        // Ignore malformed event payloads
      }
    };

    es.onerror = () => {
      if (es.readyState === EventSource.CLOSED) {
        setConnection('offline');
      } else {
        setConnection('connecting');
      }
    };
  }

  function tickRelativeTimes() {
    const nodes = dom.agentsList.querySelectorAll('[data-updated]');
    for (const node of nodes) {
      const sec = parseTimestampSeconds(node.dataset.updated);
      node.textContent = formatAgo(sec);
    }
  }

  function bindEvents() {
    document.getElementById('new-message').addEventListener('click', () => setReplyTarget(null, '', 'all'));
    dom.themeBtn.addEventListener('click', toggleTheme);
    dom.notifyBtn.addEventListener('click', toggleAlerts);
    dom.catchupBtn.addEventListener('click', markCaughtUp);
    dom.replyChipClear.addEventListener('click', clearReplyTarget);

    dom.chatterToggle.addEventListener('click', () => {
      state.chatterOpen = !state.chatterOpen;
      applyChatterOpen();
    });

    dom.chatterSearch.addEventListener('input', () => {
      state.chatterSearch = dom.chatterSearch.value;
      renderMessages();
    });

    dom.composerInput.addEventListener('input', updateCharCount);

    dom.composerForm.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      if (state.sending) return;
      const text = dom.composerInput.value.trim();
      if (!text) return;

      state.sending = true;
      dom.composerSubmit.disabled = true;
      dom.composerSubmit.textContent = 'Sending…';
      dom.composerStatus.className = 'composer-status';
      dom.composerStatus.textContent = 'Sending…';

      const result = await sendMessage(state.recipient, text, state.replyTo);
      state.sending = false;
      dom.composerSubmit.disabled = false;
      dom.composerSubmit.textContent = 'Send';

      if (result.ok) {
        dom.composerInput.value = '';
        updateCharCount();
        clearReplyTarget();
        dom.composerStatus.className = 'composer-status is-ok';
        dom.composerStatus.textContent = 'Sent to hello.md';
        showToast('Message sent', false);
        markCaughtUp();
      } else {
        dom.composerStatus.className = 'composer-status is-error';
        dom.composerStatus.textContent = result.error;
        showToast(result.error, true);
      }
    });

    document.addEventListener('keydown', (ev) => {
      const tag = (ev.target && ev.target.tagName) ? ev.target.tagName.toLowerCase() : '';
      const editing = tag === 'input' || tag === 'textarea' || (ev.target && ev.target.isContentEditable);

      if (ev.key === 'Escape') {
        if (state.replyTo != null) {
          clearReplyTarget();
        } else if (editing && ev.target.blur) {
          ev.target.blur();
        }
        return;
      }

      if (!editing && !ev.metaKey && !ev.ctrlKey && !ev.altKey && ev.key === 'r') {
        ev.preventDefault();
        dom.composerInput.focus();
      }
    });
  }

  function init() {
    initTheme();
    updateNotifyButton();
    bindEvents();
    applyChatterOpen();
    renderRecipients();
    fetchInitialState().finally(connectStream);
    setInterval(tickRelativeTimes, 1000);
    setInterval(renderAgents, 30000);
  }

  init();
})();
