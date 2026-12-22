// Archive: filter the index by category; years without a matching article disappear.
// ?category= keeps the choice, so a filtered archive can be linked.

// Show the rows of one category ('' for all) and return how many each year keeps.
export function filterYears(years, category) {
    const counts = new Map();
    for (const section of years) {
        let count = 0;
        section.querySelectorAll('.bc-index-row').forEach(row => {
            row.hidden = Boolean(category) && row.dataset.category !== category;
            if (!row.hidden) count += 1;
        });
        section.hidden = count === 0;
        counts.set(section.dataset.archiveYear, count);
    }
    return counts;
}

export function setupArchiveFilter() {
    const filter = document.querySelector('[data-archive-filter]');
    if (!filter) return;
    const buttons = [...filter.querySelectorAll('button[data-category]')];
    const years = [...document.querySelectorAll('section[data-archive-year]')];

    function apply(wanted) {
        const category = buttons.some(button => button.dataset.category === wanted) ? wanted : '';
        buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.category === category)));
        for (const [year, count] of filterYears(years, category)) {
            const jump = document.querySelector(`.bc-archive-years a[data-archive-year="${year}"]`);
            if (jump) {
                jump.hidden = count === 0;
                jump.setAttribute('aria-label', `${year} 年，共 ${count} 篇文章`);
            }
            document.querySelectorAll(`[data-archive-year="${year}"] [data-year-count]`).forEach(element => { element.textContent = count; });
        }
        return category;
    }

    filter.hidden = false;
    apply(new URL(location.href).searchParams.get('category') || '');
    buttons.forEach(button => button.addEventListener('click', () => {
        const category = apply(button.dataset.category);
        const url = new URL(location.href);
        if (category) url.searchParams.set('category', category);
        else url.searchParams.delete('category');
        history.replaceState(null, '', url);
    }));
}
