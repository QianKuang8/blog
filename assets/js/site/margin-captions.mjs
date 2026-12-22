// On wide windows site.css moves image captions into the margin. One that would touch the notes
// beside the heading or the caption above it goes back under its image.

// Which captions do not fit, given { top, bottom } boxes in page order and where the notes end.
export function crowded(boxes, occupiedUntil) {
    return boxes.map(box => {
        if (box.top < occupiedUntil + 12) return true;
        occupiedUntil = box.bottom;
        return false;
    });
}

export function setupMarginCaptions() {
    const notes = document.querySelector('.margin');
    const captions = [...document.querySelectorAll('.article .prose > p:has(> .image-link, > img) + p:has(> em:only-child)')];
    if (!notes || !captions.length) return;
    const place = () => {
        captions.forEach(caption => caption.classList.remove('caption-below'));
        if (getComputedStyle(captions[0]).position !== 'absolute') return;
        const end = Math.max(0, ...[...notes.children].map(note => note.getBoundingClientRect().bottom));
        crowded(captions.map(caption => caption.getBoundingClientRect()), end)
            .forEach((below, index) => captions[index].classList.toggle('caption-below', below));
    };
    place();
    addEventListener('load', place);
    addEventListener('resize', place);
}
