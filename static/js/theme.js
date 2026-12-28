/* 主题切换 + 导航栏滚动变实色 */
(function () {
  'use strict';

  var root = document.documentElement;
  var toggleBtn = document.getElementById('themeToggle');
  var nav = document.getElementById('siteNav');

  /* 深浅模式切换（记忆到 localStorage） */
  function applyTheme(dark, persist) {
    root.classList.toggle('dark', dark);
    if (toggleBtn) toggleBtn.textContent = dark ? '☀️' : '🌙';
    if (persist) localStorage.setItem('theme', dark ? 'dark' : 'light');
  }

  applyTheme(root.classList.contains('dark'), false);

  if (toggleBtn) {
    toggleBtn.addEventListener('click', function () {
      applyTheme(!root.classList.contains('dark'), true);
    });
  }

  /* Banner 页：导航栏滚动后由透明变实色 */
  function syncNav() {
    if (!nav || !nav.classList.contains('nav-transparent')) return;
    nav.classList.toggle('nav-solid', window.scrollY > 40);
  }

  window.addEventListener('scroll', syncNav, { passive: true });
  syncNav();
})();
