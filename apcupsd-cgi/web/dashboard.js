(function () {
  'use strict';
  var params = new URLSearchParams(location.search);
  var chosen = params.get('view');
  if (chosen === 'classic' || chosen === 'dashboard') localStorage.setItem('upsView', chosen);
  var saved = localStorage.getItem('upsView');
  var settings;
  var openDetails = {};

  function el(tag, text, cls) {
    var node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  }

  function number(value) { var n = parseFloat(value); return isNaN(n) ? null : n; }

  function stateOf(ups) {
    if (!ups.reachable) return ['bad', 'Unreachable', 'No answer from the apcupsd service at ' + ups.host + '.'];
    var status = (ups.data.STATUS || '').trim();
    if (!status) return ['bad', 'No data', 'The service is running but is not hearing from the UPS.'];
    if (/COMMLOST/.test(status)) return ['bad', 'Connection lost', 'apcupsd lost contact with the UPS.'];
    if (/ONBATT/.test(status)) return ['warn', 'On battery', ''];
    if (/LOWBATT|REPLACEBATT|OVERLOAD/.test(status)) return ['warn', status, ''];
    if (/ONLINE/.test(status)) return ['ok', 'Online', status === 'ONLINE' ? '' : status];
    return ['warn', status, ''];
  }

  // apcupsd reports temperature in Celsius; settings.temperatureUnit "F" converts it for display.
  function reading(key, raw) {
    var n = number(raw);
    if (n !== null && key === 'ITEMP' && String(settings.temperatureUnit).toUpperCase() === 'F') {
      return { n: Math.round((n * 9 / 5 + 32) * 10) / 10, unit: '\u00b0F' };
    }
    return { n: n, unit: key === 'ITEMP' ? '\u00b0C' : null };
  }

  function meter(spec, data) {
    var value = reading(spec.key, data[spec.key]), n = value.n;
    if (n === null) return null;
    var low = (spec.warnBelow !== undefined && n < spec.warnBelow) || (spec.warnAbove !== undefined && n > spec.warnAbove);
    var box = el('div', undefined, low ? 'meter low' : 'meter');
    var row = el('div');
    row.append(el('span', spec.label), el('strong', n + ' ' + (value.unit || spec.unit || '') + (low ? ' (check)' : '')));
    box.append(row);
    if (spec.max) {
      var bar = el('span', undefined, 'bar'), fill = el('i');
      bar.style.display = 'block';
      fill.style.width = Math.max(0, Math.min(100, n / spec.max * 100)) + '%';
      bar.append(fill);
      box.append(bar);
    }
    return box;
  }

  function list(pairs) {
    var dl = el('dl');
    pairs.forEach(function (p) { dl.append(el('dt', p[0]), el('dd', p[1])); });
    return dl;
  }

  function card(ups) {
    var state = stateOf(ups);
    var box = el('section', undefined, 'ups ' + state[0]);
    box.append(el('h2', ups.name), el('p', state[1], 'state'));
    if (state[2]) box.append(el('p', state[2], 'note'));
    if (state[0] !== 'bad') {
      settings.meters.forEach(function (spec) { var m = meter(spec, ups.data); if (m) box.append(m); });
      var rows = settings.details.filter(function (d) { return ups.data[d.key] !== undefined; }).map(function (d) {
        var r = reading(d.key, ups.data[d.key]);
        var unit = r.unit || d.unit;
        var value = unit && r.n !== null ? r.n + ' ' + unit : ups.data[d.key];
        return [d.label, value];
      });
      if (rows.length) box.append(list(rows));
    }
    var keys = Object.keys(ups.data);
    if (keys.length) {
      var all = el('details');
      all.open = !!openDetails[ups.name];
      all.addEventListener('toggle', function () { openDetails[ups.name] = all.open; });
      all.append(el('summary', 'All data'), list(keys.map(function (k) { return [k, ups.data[k]]; })));
      box.append(all);
    }
    return box;
  }

  var updated = document.getElementById('updated');
  var lastGood = '';

  function refresh() {
    fetch('status.json', { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (status) {
        lastGood = status.time;
        updated.textContent = 'Updated ' + status.time;
        updated.className = '';
        var main = document.getElementById('upses');
        main.replaceChildren.apply(main, status.upses.map(card));
      })
      .catch(function () {
        updated.textContent = 'Cannot reach the status page. ' + (lastGood ? 'Showing values from ' + lastGood + '.' : '');
        updated.className = 'stale';
      })
      .then(function () { setTimeout(refresh, Math.max(3, settings.refreshSeconds || 10) * 1000); });
  }

  fetch('settings.json', { cache: 'no-store' })
    .then(function (r) { return r.json(); })
    .catch(function () {
      updated.textContent = 'settings.json could not be read. Check it for a typing mistake.';
      updated.className = 'stale';
      return null;
    })
    .then(function (loaded) {
      if (!loaded) return;
      settings = loaded;
      settings.meters = settings.meters || [];
      settings.details = settings.details || [];
      if ((saved || settings.defaultView) === 'classic') { location.replace('multimon.cgi'); return; }
      if (settings.theme === 'light' || settings.theme === 'dark') document.documentElement.dataset.theme = settings.theme;
      document.title = document.getElementById('title').textContent = settings.title || 'UPS status';
      refresh();
    });

  document.getElementById('classic').addEventListener('click', function () { localStorage.setItem('upsView', 'classic'); });
}());
