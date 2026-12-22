export function setupHeadingAnchors() {
    // Native anchors remain usable without JavaScript; copy adds a shareable URL.
    document.querySelectorAll('[data-heading-anchor]').forEach(anchor => {
        anchor.addEventListener('click', () => {
            const url = new URL(anchor.href);
            url.searchParams.delete('focus');
            navigator.clipboard?.writeText(url.href).catch(() => {});
        });
    });
}
