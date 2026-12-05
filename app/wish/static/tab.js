document.addEventListener('DOMContentLoaded', () => {
  const DEFAULT_TAB = 'current-user';
  const tabs = document.querySelectorAll('.tab-link');
  const contents = document.querySelectorAll('.tab-content');
  const select = document.getElementById('tab-select'); // null if not rendered

  const store = {
    get() { try { return localStorage.getItem('activeTab'); } catch { return null; } },
    set(v) { try { localStorage.setItem('activeTab', v); } catch { /* ignore */ } },
  };

  function setActiveTab(tabId) {
    const content = document.getElementById(tabId);
    const exists = [...tabs].some(t => t.dataset.tab === tabId);
    if (!content || !exists) return false;

    tabs.forEach(t => t.classList.toggle('is-active', t.dataset.tab === tabId));
    contents.forEach(c => c.classList.toggle('is-active', c === content));
    if (select) select.value = tabId; // keep dropdown in sync
    store.set(tabId);
    return true;
  }

  tabs.forEach(tab => {
    tab.addEventListener('click', e => {
      e.preventDefault();
      setActiveTab(tab.dataset.tab);
    });
  });

  if (select) {
    select.addEventListener('change', () => setActiveTab(select.value));
  }

  // Restore the saved tab, falling back to the default if it no longer exists
  if (!setActiveTab(store.get())) {
    setActiveTab(DEFAULT_TAB);
  }
});
