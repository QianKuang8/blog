// Resting on a link to another article or concept shows its title and summary.
export function setupPreview() {
    const links = document.querySelectorAll('a[data-preview]');
    if (!links.length || !matchMedia('(hover: hover)').matches) return;
    const card = document.createElement('div');
    card.className = 'preview';
    card.hidden = true;
    const title = document.createElement('strong');
    const text = document.createElement('span');
    card.append(title, text);
    document.body.append(card);
    let timer;
    const hide = () => { clearTimeout(timer); card.hidden = true; };
    const show = link => {
        title.textContent = link.dataset.preview;
        text.textContent = link.dataset.previewText;
        card.hidden = false;
        const line = link.getClientRects()[0];
        const below = line.bottom + 8 + card.offsetHeight < innerHeight;
        card.style.left = `${Math.max(12, Math.min(line.left, document.documentElement.clientWidth - card.offsetWidth - 12)) + scrollX}px`;
        card.style.top = `${(below ? line.bottom + 8 : line.top - card.offsetHeight - 8) + scrollY}px`;
    };
    links.forEach(link => {
        link.addEventListener('mouseenter', () => { clearTimeout(timer); timer = setTimeout(show, 250, link); });
        link.addEventListener('mouseleave', hide);
        link.addEventListener('click', hide);
    });
    addEventListener('keydown', event => { if (event.key === 'Escape') hide(); });
}
