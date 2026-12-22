// Focused reading hides the sidebar; ?focus=1 keeps the choice in the address.
export function setupFocus() {
    const focusToggle = document.querySelector('[data-focus-toggle]');
    const layout = document.querySelector('.bc-layout');
    if (!focusToggle || !layout) return;

    function updateFocus(focused) {
        layout.classList.toggle('bc-focused', focused);
        focusToggle.textContent = focused ? '退出专注阅读' : '专注阅读';
        focusToggle.setAttribute('aria-pressed', String(focused));
    }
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
