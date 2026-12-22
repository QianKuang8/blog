import assert from 'node:assert/strict';
import test, { afterEach } from 'node:test';

import { filterYears } from '../assets/js/site/archive-filter.mjs';
import { returnTarget, setupBackLink } from '../assets/js/site/back-link.mjs';
import { crowded } from '../assets/js/site/margin-captions.mjs';
import { setupPageJump, targetPage } from '../assets/js/site/page-jump.mjs';

const HOME = 'https://example.test/blog/';
const POST = `${HOME}posts/one/`;
const globals = ['document', 'location', 'addEventListener'];
afterEach(() => { for (const name of globals) delete globalThis[name]; });

test('the back link names the list, archive, search, topic or learning page a reader came from', () => {
    for (const [path, label] of [
        ['', '返回首页'], ['posts/', '返回列表'], ['posts/page/3/', '返回列表'], ['categories/%E8%A7%86%E9%A2%91%E7%AC%94%E8%AE%B0/page/2/', '返回列表'],
        ['tags/', '返回标签'], ['tags/agent/', '返回列表'], ['archives/?category=x', '返回归档'],
        ['search/?q=cursor', '返回搜索结果'], ['topics/industry/', '返回专题'], ['concepts/prompt-caching/', '返回概念'], ['sources/', '返回来源'], ['learning/', '返回学习清单']
    ]) assert.deepEqual(returnTarget(HOME + path, HOME, POST), { href: HOME + path, label }, path);
});

test('other sites, articles, unknown pages and malformed addresses keep the default link', () => {
    for (const referrer of [
        'https://other.test/blog/archives/', 'https://example.test/', 'https://example.test/other/archives/',
        `${HOME}posts/two/`, `${HOME}constructor/`, 'not a url'
    ]) assert.equal(returnTarget(referrer, HOME, POST), null, referrer);
    assert.equal(returnTarget(`${HOME}archives/`, HOME, `${HOME}archives/`), null, 'the page itself');
});

test('the back link is rewritten only when there is somewhere to return to', () => {
    const link = { href: HOME, textContent: '← 全部文章' };
    globalThis.location = { href: POST };
    globalThis.document = { referrer: '', querySelector: () => link, body: { dataset: { home: '/blog/' } } };
    setupBackLink();
    assert.deepEqual(link, { href: HOME, textContent: '← 全部文章' });
    globalThis.document.referrer = `${HOME}archives/`;
    setupBackLink();
    assert.deepEqual(link, { href: `${HOME}archives/`, textContent: '← 返回归档' });
});

test('page numbers are clamped to the pager; an empty field goes nowhere', () => {
    assert.deepEqual(['3', '0', '99', '', 'x'].map(value => targetPage(value, 6)), [3, 1, 6, null, null]);
});

function pager({ focused = true } = {}) {
    const listeners = {};
    const on = scope => (type, listener) => { listeners[`${scope}:${type}`] = listener; };
    const input = { value: '2', addEventListener: on('input'), select() {}, blur() { listeners['input:blur'](); } };
    const status = { setAttribute(name) { this[name] = true; } };
    const form = {
        hidden: true, dataset: { pages: JSON.stringify(['/blog/', '/blog/page/2/', '/blog/page/3/']) },
        querySelector: () => input, parentElement: { querySelector: () => status }, addEventListener: on('form')
    };
    globalThis.location = { href: '/blog/page/2/' };
    globalThis.document = { querySelectorAll: () => [form], hasFocus: () => focused };
    globalThis.addEventListener = on('window');
    setupPageJump();
    return { input, form, status, fire: (name, event = {}) => listeners[name]({ preventDefault() {}, ...event }) };
}

test('Enter or leaving the field opens the typed page', () => {
    for (const name of ['form:submit', 'input:blur']) {
        const page = pager();
        assert.equal(page.form.hidden, false);
        assert.equal(page.status.hidden, true, 'the plain-text page number gives way to the field');
        page.input.value = '9';
        page.fire(name);
        assert.equal(location.href, '/blog/page/3/', name);
        assert.equal(page.input.value, '3');
    }
});

test('Esc, an empty field, the current page and switching windows stay on the page', () => {
    const page = pager();
    page.input.value = '3';
    page.fire('input:keydown', { key: 'Escape' });
    assert.equal(page.input.value, '2');
    page.input.value = '';
    page.fire('form:submit');
    assert.equal(page.input.value, '2');
    page.fire('form:submit');
    assert.equal(location.href, '/blog/page/2/');
    const away = pager({ focused: false });
    away.input.value = '3';
    away.fire('input:blur');
    assert.equal(location.href, '/blog/page/2/');
    assert.equal(away.input.value, '3', 'the number waits for the reader to return');
});

test('the archive filter hides other categories and years left empty', () => {
    const year = (archiveYear, ...categories) => {
        const rows = categories.map(category => ({ dataset: { category }, hidden: false }));
        return { dataset: { archiveYear }, rows, querySelectorAll: () => rows };
    };
    const years = [year('2026', 'a', 'b', 'a'), year('2025', 'b')];
    assert.deepEqual([...filterYears(years, 'a')], [['2026', 2], ['2025', 0]]);
    assert.deepEqual(years.map(section => section.hidden), [false, true]);
    assert.deepEqual(years[0].rows.map(row => row.hidden), [false, true, false]);
    assert.deepEqual([...filterYears(years, '')], [['2026', 3], ['2025', 1]]);
    assert.deepEqual(years.map(section => section.hidden), [false, false]);
});

test('a margin caption that would touch the notes or the caption above returns under its image', () => {
    const boxes = [[100, 160], [400, 460], [465, 500], [520, 560]].map(([top, bottom]) => ({ top, bottom }));
    assert.deepEqual(crowded(boxes, 120), [true, false, true, false]);
});
