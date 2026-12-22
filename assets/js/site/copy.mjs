// Copy buttons for code blocks and for "title URL" of a post or its original.
export function setupCodeCopy() {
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
}

export function setupCopyButtons() {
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
}
