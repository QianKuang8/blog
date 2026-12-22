// Light and dark theme: the button stores a choice; without one, follow the system.
export function setupTheme() {
    const themeToggle = document.querySelector('[data-theme-toggle]');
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
}
