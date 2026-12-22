// Full-text search in the browser: the box on /search/ and the dialog that "/" opens anywhere.

// Every space-separated keyword must occur somewhere; where it occurs decides the rank.
const FIELDS = [['title', 8], ['source_title', 6], ['tags', 4], ['summary', 2], ['content', 1]];
const HINT = '多个关键词用空格分开，每个都要出现。';

// Different spellings of one thing: typing any of a group finds all of them.
const SYNONYMS = [
    ['提示词缓存', '提示缓存', 'prompt cache', 'prompt caching'],
    ['子智能体', '子 agent', 'sub-agent'],
    ['多智能体', '多 agent', 'multi-agent'],
    ['智能体', 'agent'],
    ['技能', 'skill'],
    ['评测', '评估', 'eval'],
    ['沙箱', '沙盒', 'sandbox'],
    ['代码审查', '代码评审', 'code review'],
    ['上下文工程', 'context engineering'],
    ['提示词工程', '提示工程', 'prompt engineering'],
    ['提示注入', '提示词注入', 'prompt injection'],
    ['推测解码', '投机解码', 'speculative decoding']
];
const compact = text => text.toLowerCase().replace(/[\s-]+/g, '');
const GROUPS = SYNONYMS.flatMap(group => group.map(word => [compact(word), group]))
    .sort(([a], [b]) => b.length - a.length);
const GAP = '[\\s-]*';

// A literal keyword, except that spaces and hyphens are optional where it has one
// and where Chinese, Latin letters and digits meet: 子agent = 子 Agent, gpt5 = GPT-5.
function literalPattern(text) {
    return text.trim()
        .replace(/(\p{Script=Han})(?=[a-z\d])|([a-z\d])(?=\p{Script=Han})|([a-z])(?=\d)|(\d)(?=[a-z])/giu, '$& ')
        .split(/[\s-]+/).filter(Boolean).map(part => part.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&')).join(GAP);
}

function termPattern(term) {
    const text = compact(term);
    for (const [word, group] of GROUPS) {
        const at = text.indexOf(word);
        if (at === -1) continue;
        const around = [text.slice(0, at), text.slice(at + word.length)].map(part => part && literalPattern(part));
        // An added Latin synonym starts a word, so 评测 does not match "retrieval".
        const same = group.map(other => (/^[a-z]/.test(other) ? '\\b' : '') + literalPattern(other)).join('|');
        return `${literalPattern(term)}|${[around[0], `(?:${same})`, around[1]].filter(Boolean).join(GAP)}`;
    }
    return literalPattern(term);
}

// Splits a query into keywords, keeping a known name such as "prompt caching" whole.
function parseQuery(query) {
    const words = query.split(/\s+/).filter(compact);
    const terms = [];
    for (let start = 0; start < words.length;) {
        let end = words.length;
        while (end > start + 1 && !GROUPS.some(([word]) => word === compact(words.slice(start, end).join('')))) end -= 1;
        terms.push(words.slice(start, end).join(' '));
        start = end;
    }
    const patterns = [...new Set(terms)].map(termPattern);
    return {
        terms: patterns.map(pattern => new RegExp(pattern, 'iu')),
        // The whole query comes first, so neighbouring keywords share one highlight.
        highlight: new RegExp([literalPattern(query), ...patterns].join('|'), 'giu')
    };
}

function appendHighlighted(element, text, highlight) {
    let offset = 0;
    for (const match of text.matchAll(highlight)) {
        element.append(document.createTextNode(text.slice(offset, match.index)));
        const mark = document.createElement('mark');
        mark.textContent = match[0];
        element.append(mark);
        offset = match.index + match[0].length;
    }
    element.append(document.createTextNode(text.slice(offset)));
}

function prepare(data) {
    return data.map(item => ({
        item,
        fields: FIELDS.map(([key, weight]) => [key === 'tags' ? item.tags.join(' ') : item[key] || '', weight])
    }));
}

function matches(entries, terms) {
    const found = [];
    for (const entry of entries) {
        let score = 0;
        for (const term of terms) {
            const best = Math.max(0, ...entry.fields.filter(([text]) => term.test(text)).map(([, weight]) => weight));
            if (!best) {
                score = 0;
                break;
            }
            score += best;
        }
        if (score) found.push({ item: entry.item, score, concept: Number(entry.item.category === '概念') });
    }
    // Same rank: concepts, which draw several articles together, then newer first.
    return found
        .sort((a, b) => b.score - a.score || b.concept - a.concept || (b.item.date || '').localeCompare(a.item.date || ''))
        .map(result => result.item);
}

function httpURL(value) {
    try {
        const url = new URL(value, location.href);
        return ['http:', 'https:'].includes(url.protocol) ? url : null;
    } catch {
        return null;
    }
}

function resultSnippet(item, highlight) {
    const texts = [item.summary, item.content].map(text => (text || '').replace(/\s+/g, ' ').trim());
    const text = texts.find(candidate => candidate.search(highlight) !== -1) ?? texts.find(Boolean);
    if (!text) return '';
    let start = Math.max(0, text.search(highlight) - 38);
    // Keep a UTF-16 surrogate pair intact when an excerpt starts near an emoji.
    if (start && /[\uDC00-\uDFFF]/.test(text[start])) start -= 1;
    const excerpt = [...text.slice(start)].slice(0, 120).join('');
    return (start ? '…' : '') + excerpt + (start + excerpt.length < text.length ? '…' : '');
}

function createResult(item, highlight) {
    const url = httpURL(item.permalink);
    if (!url) return null;
    const li = document.createElement('li');
    li.className = 'search-result post-row';
    const link = document.createElement('a');
    link.className = 'search-result-link';
    link.href = url.href;
    const heading = document.createElement('h2');
    appendHighlighted(heading, item.title, highlight);
    link.append(heading);
    const snippet = resultSnippet(item, highlight);
    if (snippet) {
        const excerpt = document.createElement('p');
        excerpt.className = 'search-result-snippet';
        appendHighlighted(excerpt, snippet, highlight);
        link.append(excerpt);
    }
    const meta = document.createElement('div');
    meta.className = 'meta';
    if (item.category) {
        const type = document.createElement('span');
        type.className = 'article-type';
        type.dataset.source = item.source || '';
        type.textContent = item.type || item.category;
        meta.append(type);
    }
    if (item.date) {
        const date = document.createElement('time');
        date.dateTime = item.date;
        date.textContent = item.date;
        meta.append(date);
    }
    link.append(meta);
    li.append(link);
    return li;
}

function validIndex(data) {
    return Array.isArray(data) && data.every(item => item &&
        typeof item.title === 'string' && typeof item.permalink === 'string' &&
        typeof item.summary === 'string' && typeof item.content === 'string' &&
        Array.isArray(item.tags) && item.tags.every(tag => typeof tag === 'string') &&
        (!('source_title' in item) || typeof item.source_title === 'string'));
}

// Runs one search box. With shareable, the query is kept in ?q= so results can be linked.
// Returns { open }, which loads the index the first time and focuses the field.
export function createSearch(box, { shareable = false } = {}) {
    const part = name => box.querySelector(`[data-search-${name}]`);
    const [input, results, status, retry] = ['input', 'results', 'status', 'retry'].map(part);
    let entries = [];
    let state = 'idle';
    let composing = false;
    if (shareable) input.value = (new URL(location.href).searchParams.get('q') || '').slice(0, 64);

    function retainQuery(query) {
        const url = new URL(location.href);
        if (query) url.searchParams.set('q', query);
        else url.searchParams.delete('q');
        if (url.href !== location.href) history.replaceState(null, '', url.href);
    }

    function search() {
        results.replaceChildren();
        const query = input.value.trim();
        if (shareable) retainQuery(query);
        if (state !== 'ready') return;
        if (!query) {
            status.textContent = HINT;
            return;
        }
        const { terms, highlight } = parseQuery(query);
        const cards = matches(entries, terms).map(item => createResult(item, highlight)).filter(Boolean);
        results.append(...cards);
        status.textContent = cards.length ? `找到 ${cards.length} 条结果` : '没有找到，试试更短的关键词。';
    }

    async function load() {
        if (state === 'loading' || state === 'ready') return;
        state = 'loading';
        status.textContent = '正在加载搜索…';
        results.setAttribute('aria-busy', 'true');
        retry.hidden = true;
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), 15000);
        try {
            const response = await fetch(box.dataset.indexUrl, { signal: controller.signal });
            if (!response.ok) throw new Error('Search index unavailable');
            const data = await response.json();
            if (!validIndex(data)) throw new Error('Invalid search index');
            entries = prepare(data);
            state = 'ready';
            // A reader can type before the request finishes, or while retrying it.
            if (!composing) search();
            else status.textContent = HINT;
        } catch {
            state = 'error';
            results.replaceChildren();
            status.textContent = '暂时无法搜索，请重试。';
            retry.hidden = false;
        } finally {
            clearTimeout(timeout);
            results.setAttribute('aria-busy', 'false');
        }
    }

    input.addEventListener('compositionstart', () => { composing = true; });
    input.addEventListener('compositionend', () => { composing = false; search(); });
    input.addEventListener('input', event => { if (!composing && !event.isComposing) search(); });
    // Safari's native clear button also emits a search event.
    input.addEventListener('search', () => { if (!composing) search(); });
    retry.addEventListener('click', () => { input.focus(); load(); });
    box.addEventListener('keydown', event => {
        if (composing || event.isComposing || event.altKey || event.ctrlKey || event.metaKey) return;
        const active = document.activeElement;
        if (event.key === 'Escape') {
            // Esc clears a query first; on an empty field it closes the dialog.
            if (!input.value) return;
            event.preventDefault();
            input.value = '';
            search();
            input.focus();
            return;
        }
        const links = [...results.querySelectorAll('.search-result-link')];
        if (!links.length) return;
        if (event.key === 'Enter' && active === input) {
            event.preventDefault();
            links[0].click();
            return;
        }
        if (!['ArrowDown', 'ArrowUp'].includes(event.key)) return;
        const current = links.indexOf(active);
        if (active !== input && current === -1) return;
        event.preventDefault();
        if (event.key === 'ArrowDown') links[Math.min(current + 1, links.length - 1)].focus();
        else if (current <= 0) input.focus();
        else links[current - 1].focus();
    });
    return { open() { load(); input.focus(); } };
}

export function setupSearch() {
    const box = document.querySelector('[data-search]');
    if (!box) return;
    const dialog = document.querySelector('[data-search-dialog]');
    const search = createSearch(box, { shareable: !dialog });
    const open = () => {
        if (dialog && !dialog.open) dialog.showModal();
        search.open();
    };
    if (dialog) dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
    else search.open();
    document.querySelectorAll('[data-search-open]').forEach(link => link.addEventListener('click', event => {
        if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        open();
    }));
    // "/" searches from anywhere; keys typed into a field are left alone.
    addEventListener('keydown', event => {
        if (event.key !== '/' || event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey) return;
        if (event.target instanceof Element && event.target.closest('input, textarea, select, [contenteditable]')) return;
        event.preventDefault();
        open();
    });
}
