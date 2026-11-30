document.addEventListener('click', (event) => {
    const button = event.target.closest('.dog-buy-modules button');
    if (!button) return;
    if (button.dataset.repoPopup) {
        const dialog = document.getElementById(button.dataset.repoPopup);
        if (dialog && !dialog.open) dialog.showModal();
    } else if (button.hasAttribute('data-close-repo-popup')) {
        button.closest('dialog')?.close();
    }
});
