/* ui.js — küçük arayüz davranışları: mobil menü, header gölgesi, yıl */
(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    /* mobil menü */
    var toggle = document.querySelector('.nav-toggle');
    var nav = document.getElementById('site-nav');
    if (toggle && nav) {
      toggle.addEventListener('click', function () {
        var open = nav.classList.toggle('is-open');
        toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      nav.addEventListener('click', function (e) {
        if (e.target.tagName === 'A') {
          nav.classList.remove('is-open');
          toggle.setAttribute('aria-expanded', 'false');
        }
      });
    }

    /* kaydırınca header'a çizgi */
    var header = document.querySelector('.header');
    if (header) {
      var onScroll = function () {
        header.classList.toggle('is-scrolled', window.scrollY > 8);
      };
      window.addEventListener('scroll', onScroll, { passive: true });
      onScroll();
    }

    /* footer yılı */
    var year = document.getElementById('year');
    if (year) year.textContent = String(new Date().getFullYear());

  });
})();
