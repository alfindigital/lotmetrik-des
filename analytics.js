(function (window, document) {
  'use strict';

  // Antrean gtag/clarity langsung aktif: event dari skrip lain tetap tersimpan
  // dan terkirim begitu skrip pihak ketiga selesai dimuat.
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () {
    window.dataLayer.push(arguments);
  };
  window.gtag('js', new Date());
  window.gtag('config', 'G-KJVN9Z014V');

  window.clarity = window.clarity || function () {
    (window.clarity.q = window.clarity.q || []).push(arguments);
  };

  // Skrip GA4 + Clarity berat (TBT HP ±0,6 dtk). Dimuat 3 dtk setelah halaman
  // selesai, atau lebih cepat saat pengunjung menyentuh/mengetik (scroll tidak dipakai: geser otomatis saat render ikut memicu) (keputusan owner 21 Des 2026).
  var DELAY_MS = 3000;
  var EVENTS = ['pointerdown', 'keydown', 'touchstart'];
  var loaded = false;

  function inject(src) {
    var tag = document.createElement('script');
    tag.async = true;
    tag.src = src;
    var firstScript = document.getElementsByTagName('script')[0];
    firstScript.parentNode.insertBefore(tag, firstScript);
  }

  function loadAnalytics() {
    if (loaded) return;
    loaded = true;
    EVENTS.forEach(function (e) {
      window.removeEventListener(e, loadAnalytics, true);
    });
    inject('https://www.googletagmanager.com/gtag/js?id=G-KJVN9Z014V');
    inject('https://www.clarity.ms/tag/xrvlyaao2k');
  }

  EVENTS.forEach(function (e) {
    window.addEventListener(e, loadAnalytics, { capture: true, passive: true, once: true });
  });

  function schedule() {
    setTimeout(loadAnalytics, DELAY_MS);
  }
  if (document.readyState === 'complete') schedule();
  else window.addEventListener('load', schedule, { once: true });
})(window, document);
