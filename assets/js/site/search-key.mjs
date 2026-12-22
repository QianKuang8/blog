export function setupSearchKey() {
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
}
