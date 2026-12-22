// Links into a folded learning group open it.
export function setupLearning() {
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
}
