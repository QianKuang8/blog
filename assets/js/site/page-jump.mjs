// List pagers: type a page number, then press Enter or leave the field to go there; Esc cancels.

// The page to open: out-of-range numbers mean the first or last page; null when nothing was typed.
export function targetPage(value, total) {
    const number = Number.parseInt(value, 10);
    return Number.isInteger(number) ? Math.min(Math.max(number, 1), total) : null;
}

export function setupPageJump() {
    document.querySelectorAll('[data-page-jump]').forEach(form => {
        const input = form.querySelector('input');
        let pages;
        try { pages = JSON.parse(form.dataset.pages); } catch { return; }
        if (!input || !Array.isArray(pages) || !pages.length) return;
        const current = input.value;
        const reset = () => { input.value = current; };
        let leaving = false;
        const go = () => {
            const target = targetPage(input.value, pages.length);
            if (target === null) return reset();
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
}
