// These portfolio forms deliberately do not send or store personal data.
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-demo-form]').forEach(form => {
        form.addEventListener('submit', event => {
            event.preventDefault();
            const status = form.querySelector('[role="status"]');
            status.textContent = 'Demo complete. Your details were not sent or stored.';
        });
    });
});
