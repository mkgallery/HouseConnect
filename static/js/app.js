(() => {
  const body = document.body;
  const theme = localStorage.getItem('houseconnect-theme');
  if (theme === 'dark') body.classList.add('dark');
  document.getElementById('themeToggle')?.addEventListener('click', () => {
    body.classList.toggle('dark');
    localStorage.setItem('houseconnect-theme', body.classList.contains('dark') ? 'dark' : 'light');
  });
  let swahili = localStorage.getItem('houseconnect-language') === 'sw';
  const applyLanguage = () => {
    document.documentElement.lang = swahili ? 'sw' : 'en';
    document.querySelectorAll('[data-en][data-sw]').forEach(el => el.textContent = el.dataset[swahili ? 'sw' : 'en']);
    const toggle = document.getElementById('languageToggle');
    if (toggle) toggle.textContent = swahili ? 'EN' : 'SW';
  };
  applyLanguage();
  document.getElementById('languageToggle')?.addEventListener('click', () => {
    swahili = !swahili;
    localStorage.setItem('houseconnect-language', swahili ? 'sw' : 'en');
    applyLanguage();
  });
})();
