(() => {
    const themeToggle = document.querySelector('[data-theme-toggle]');
    const focusToggle = document.querySelector('[data-focus-toggle]');
    const layout = document.querySelector('.bc-layout');
    const colorScheme = matchMedia('(prefers-color-scheme: dark)');

    function updateTheme(dark) {
        document.documentElement.dataset.theme = dark ? 'dark' : 'light';
        if (themeToggle) {
            const label = `切换为${dark ? '浅色' : '深色'}主题`;
            themeToggle.setAttribute('aria-label', label);
            themeToggle.title = label;
        }
    }
    if (themeToggle) {
        themeToggle.hidden = false;
        updateTheme(document.documentElement.dataset.theme === 'dark');
        themeToggle.addEventListener('click', () => {
            const dark = document.documentElement.dataset.theme !== 'dark';
            updateTheme(dark);
            try { localStorage.setItem('pref-theme', dark ? 'dark' : 'light'); } catch {}
        });
    }
    colorScheme.addEventListener('change', event => {
        let preference;
        try { preference = localStorage.getItem('pref-theme'); } catch {}
        if (preference !== 'light' && preference !== 'dark') updateTheme(event.matches);
    });

    function updateFocus(focused) {
        layout.classList.toggle('bc-focused', focused);
        focusToggle.textContent = focused ? '退出专注阅读' : '专注阅读';
        focusToggle.setAttribute('aria-pressed', String(focused));
    }
    if (focusToggle && layout) {
        focusToggle.hidden = false;
        updateFocus(new URL(location.href).searchParams.get('focus') === '1');
        focusToggle.addEventListener('click', () => {
            const focused = !layout.classList.contains('bc-focused');
            updateFocus(focused);
            const url = new URL(location.href);
            if (focused) url.searchParams.set('focus', '1');
            else url.searchParams.delete('focus');
            history.replaceState(null, '', url);
        });
        addEventListener('popstate', () => {
            updateFocus(new URL(location.href).searchParams.get('focus') === '1');
        });
    }

    function revealLearningGroup() {
        const group = document.getElementById(location.hash.slice(1));
        if (group?.matches('details[data-learning-group]')) group.open = true;
    }
    revealLearningGroup();
    addEventListener('hashchange', revealLearningGroup);
    document.querySelectorAll('[data-learning-reveal]').forEach(link => {
        link.addEventListener('click', () => {
            const group = document.getElementById(link.hash.slice(1));
            if (group?.matches('details[data-learning-group]')) group.open = true;
        });
    });

    document.querySelectorAll('.post-content pre').forEach(pre => {
        const code = pre.querySelector('code');
        if (!code || !navigator.clipboard) return;
        const wrapper = document.createElement('div');
        wrapper.className = 'code-block';
        pre.before(wrapper);
        wrapper.append(pre);
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'copy-code';
        button.textContent = '复制';
        button.setAttribute('aria-label', '复制代码');
        button.setAttribute('aria-live', 'polite');
        button.addEventListener('click', async () => {
            try {
                await navigator.clipboard.writeText(code.innerText);
                button.textContent = '已复制';
            } catch {
                button.textContent = '请手动复制';
            }
            setTimeout(() => { button.textContent = '复制'; }, 1800);
        });
        wrapper.append(button);
    });

    // Small copy buttons under an article heading: "title URL" of this post or its original.
    document.querySelectorAll('[data-copy]').forEach(button => {
        if (!navigator.clipboard) return;
        button.hidden = false;
        const label = button.getAttribute('aria-label');
        button.addEventListener('click', async () => {
            let message = '已复制';
            try {
                await navigator.clipboard.writeText(button.dataset.copy);
                button.classList.add('is-copied');
            } catch {
                message = '复制失败，请手动复制';
            }
            button.setAttribute('aria-label', message);
            button.title = message;
            setTimeout(() => {
                button.classList.remove('is-copied');
                button.setAttribute('aria-label', label);
                button.title = label;
            }, 1500);
        });
    });

    // Article images open their original file in an overlay over the article; Esc or a click closes it.
    const viewer = document.createElement('dialog');
    const viewerImage = document.createElement('img');
    viewer.className = 'bc-image-viewer';
    viewer.setAttribute('aria-label', '原图');
    viewer.append(viewerImage);
    viewer.addEventListener('click', () => viewer.close());
    viewer.addEventListener('close', () => viewerImage.removeAttribute('src'));
    document.querySelectorAll('.bc-image-link').forEach(link => {
        link.addEventListener('click', event => {
            if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || !viewer.showModal) return;
            event.preventDefault();
            viewerImage.src = link.href;
            viewerImage.alt = link.querySelector('img')?.alt ?? '';
            if (!viewer.isConnected) document.body.append(viewer);
            viewer.showModal();
        });
    });

    // Native anchors remain usable without JavaScript; copy adds a shareable URL.
    document.querySelectorAll('[data-heading-anchor]').forEach(anchor => {
        anchor.addEventListener('click', () => {
            const url = new URL(anchor.href);
            url.searchParams.delete('focus');
            url.searchParams.delete('learning');
            navigator.clipboard?.writeText(url.href).catch(() => {});
        });
    });
    // The article's back link returns to the page of this site the reader came from (a list page,
    // the archive, search results, a topic or the learning list); otherwise it stays on the home page.
    const backLink = document.querySelector('[data-back-link]');
    if (backLink && document.referrer) {
        try {
            const from = new URL(document.referrer);
            const home = new URL(backLink.href);
            const parts = from.pathname.startsWith(home.pathname)
                ? from.pathname.slice(home.pathname.length).split('/').filter(Boolean).map(decodeURIComponent)
                : null;
            const labels = { page: '返回列表', categories: '返回列表', tags: parts?.length > 1 ? '返回列表' : '返回主题浏览', archives: '返回归档', search: '返回搜索结果', topics: '返回专题', learning: '返回学习清单' };
            const label = parts && (parts.length ? (Object.hasOwn(labels, parts[0]) && labels[parts[0]]) : '返回列表');
            if (from.origin === home.origin && label && from.href !== location.href) {
                backLink.href = from.href;
                backLink.textContent = `← ${label}`;
            }
        } catch {}
    }

    // Archive: filter the index by category; years without a matching article disappear.
    const archiveFilter = document.querySelector('[data-archive-filter]');
    if (archiveFilter) {
        const buttons = [...archiveFilter.querySelectorAll('button[data-category]')];
        const years = [...document.querySelectorAll('section[data-archive-year]')];
        const applyFilter = category => {
            if (!buttons.some(button => button.dataset.category === category)) category = '';
            buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.category === category)));
            years.forEach(section => {
                const year = section.dataset.archiveYear;
                let count = 0;
                section.querySelectorAll('.bc-index-row').forEach(row => {
                    const shown = !category || row.dataset.category === category;
                    row.hidden = !shown;
                    if (shown) count += 1;
                });
                section.hidden = count === 0;
                const jump = document.querySelector(`.bc-archive-years a[data-archive-year="${year}"]`);
                if (jump) {
                    jump.hidden = count === 0;
                    jump.setAttribute('aria-label', `${year} 年，共 ${count} 篇文章`);
                }
                document.querySelectorAll(`[data-archive-year="${year}"] [data-year-count]`).forEach(element => { element.textContent = count; });
            });
            return category;
        };
        archiveFilter.hidden = false;
        applyFilter(new URL(location.href).searchParams.get('category') || '');
        buttons.forEach(button => button.addEventListener('click', () => {
            const category = applyFilter(button.dataset.category);
            const url = new URL(location.href);
            if (category) url.searchParams.set('category', category);
            else url.searchParams.delete('category');
            history.replaceState(null, '', url);
        }));
    }

    // List pagers: type a page number, then press Enter or leave the field to go there; Esc cancels.
    // Out-of-range numbers go to the first or last page; an empty field or the current page stays put.
    document.querySelectorAll('[data-page-jump]').forEach(form => {
        const input = form.querySelector('input');
        let pages;
        try { pages = JSON.parse(form.dataset.pages); } catch { return; }
        if (!input || !Array.isArray(pages) || !pages.length) return;
        const current = input.value;
        const reset = () => { input.value = current; };
        let leaving = false;
        const go = () => {
            const number = Number.parseInt(input.value, 10);
            if (!Number.isInteger(number)) return reset();
            const target = Math.min(Math.max(number, 1), pages.length);
            input.value = String(target);
            if (target === Number(current) || leaving) return;
            leaving = true;
            location.href = pages[target - 1];
        };
        form.parentElement.querySelector('[data-page-status]')?.setAttribute('hidden', '');
        form.hidden = false;
        input.addEventListener('focus', () => input.select());
        input.addEventListener('input', () => { input.value = input.value.replace(/\D/g, ''); });
        input.addEventListener('keydown', event => {
            if (event.key === 'Escape') { reset(); input.blur(); }
        });
        // Switching to another window also blurs the field; keep the number for when the reader returns.
        input.addEventListener('blur', () => { if (document.hasFocus()) go(); });
        form.addEventListener('submit', event => { event.preventDefault(); go(); });
        addEventListener('pageshow', () => { leaving = false; reset(); });
    });

    // "/" jumps to search from anywhere; keys typed into a field are left alone.
    const searchField = document.querySelector('.bc-search input, #searchInput');
    document.querySelectorAll('[data-search-key]').forEach(key => { key.hidden = false; });
    addEventListener('keydown', event => {
        if (event.key !== '/' || event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey) return;
        if (event.target instanceof Element && event.target.closest('input, textarea, select, [contenteditable]')) return;
        event.preventDefault();
        if (searchField) searchField.focus();
        else if (document.body.dataset.searchUrl) location.href = document.body.dataset.searchUrl;
    });

    const toc = document.querySelector('.bc-toc');
    if (toc && 'IntersectionObserver' in window) {
        // Only outline entries; the "back to top" link is not a section.
        const links = [...toc.querySelectorAll('nav a[href^="#"]')];
        const headings = links.map(link => document.getElementById(decodeURIComponent(link.hash.slice(1)))).filter(Boolean);
        const observer = new IntersectionObserver(entries => {
            const visible = entries.filter(entry => entry.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
            if (!visible.length) return;
            links.forEach(link => {
                if (decodeURIComponent(link.hash.slice(1)) === visible[0].target.id) link.setAttribute('aria-current', 'location');
                else link.removeAttribute('aria-current');
            });
        }, { rootMargin: '-5% 0px -70% 0px' });
        headings.forEach(heading => observer.observe(heading));
    }
})();
