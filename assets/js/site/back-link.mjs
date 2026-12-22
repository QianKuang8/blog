const LABELS = {
    posts: '返回列表', categories: '返回列表', tags: '返回列表', archives: '返回归档', sources: '返回来源',
    search: '返回搜索结果', topics: '返回专题', concepts: '返回概念', learning: '返回学习清单'
};

// The page of this site a reader came from, when it is a list, the archive, search results,
// a topic, a concept, the sources or the learning list; null for other sites, other articles and unknown pages.
export function returnTarget(referrer, homeHref, currentHref) {
    try {
        const from = new URL(referrer);
        const home = new URL(homeHref);
        if (from.origin !== home.origin || !from.pathname.startsWith(home.pathname) || from.href === currentHref) return null;
        const parts = from.pathname.slice(home.pathname.length).split('/').filter(Boolean);
        if (!parts.length) return { href: from.href, label: '返回首页' };
        // Another article is not a list.
        if (parts[0] === 'posts' && parts.length > 1 && parts[1] !== 'page') return null;
        if (parts[0] === 'tags' && parts.length === 1) return { href: from.href, label: '返回标签' };
        return Object.hasOwn(LABELS, parts[0]) ? { href: from.href, label: LABELS[parts[0]] } : null;
    } catch {
        return null;
    }
}

export function setupBackLink() {
    const link = document.querySelector('[data-back-link]');
    const target = link && document.referrer && returnTarget(document.referrer, new URL(document.body.dataset.home, location.href).href, location.href);
    if (!target) return;
    link.href = target.href;
    link.textContent = `← ${target.label}`;
}
