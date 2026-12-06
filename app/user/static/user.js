document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape') {
    window.location.href = document.getElementById('cancel-btn').href;
  }
});
