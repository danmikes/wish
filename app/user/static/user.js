document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape') {
    const cancel = document.getElementById('cancel-btn');
    if (cancel) window.location.href = cancel.href;
  }
});
