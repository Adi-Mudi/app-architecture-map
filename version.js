/* Single source of truth for the Workshop version (SemVer 2.0.0).
   Bump ONLY this value on every change; every page header reads it. */
window.WORKSHOP_VERSION = '2.5.1010';
(function () {
  function fill() {
    var els = document.querySelectorAll('[data-version]');
    for (var i = 0; i < els.length; i++) els[i].textContent = window.WORKSHOP_VERSION;
  }
  fill();
  document.addEventListener('DOMContentLoaded', fill);
})();
