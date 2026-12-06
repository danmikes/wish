if (!window._escCancelBound) {
  window._escCancelBound = true;
  window.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    e.preventDefault();
    const cancel = document.getElementById('cancel-btn');
    if (cancel) window.location.assign(cancel.href);
  }, true);
}
