document.addEventListener('click', function (e) {
  var t = e.target;
  if (t && t.dataset && t.dataset.fill) {
    var v = t.dataset.fill.split('|');
    var ids = (t.dataset.ids || 'email|password').split('|');
    ids.forEach(function (id, i) { var el = document.getElementById(id); if (el) el.value = v[i]; });
  }
  if (t && t.dataset && t.dataset.confirm && !window.confirm(t.dataset.confirm)) e.preventDefault();
});
