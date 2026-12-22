// Mark the section being read in the article outline.
export function setupToc() {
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
}
