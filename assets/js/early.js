/* early.js — roda antes de pintar a página: marca JS, idioma salvo e garante que nada fique escondido */
(function () {
  var d = document.documentElement, l = null;
  d.classList.add('js');
  // movimento reduzido: marcado cedo para a lente já nascer estática
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) d.classList.add('rm');
  try { l = localStorage.getItem('lang'); } catch (e) {}
  if (l !== 'pt' && l !== 'en') l = (navigator.language || '').toLowerCase().indexOf('pt') === 0 ? 'pt' : 'en';
  d.classList.add('l-' + l);
  d.lang = l === 'pt' ? 'pt-BR' : 'en';
})();
