(function () {
  'use strict';
  var IDS = ['bw','bh','aw','ah','lip','weight'];
  var DEMO = ['240','300','160','220','3','8'];
  var LABELS = ['卡纸宽','卡纸高','纸画宽','纸画高','每边压住','下边多留'];
  var out = function (id) { return document.getElementById(id); };
  var inputs = IDS.map(out);
  var status = out('status');
  // Parse integer tenths of a millimetre. Every final coordinate is an integer twentieth (0.05 mm).
  function inputDec(raw, minimum, maximum) {
    var t = raw.trim().replace(/[０-９]/g, function (d) {
      return String(d.charCodeAt(0) - 65296);
    }).replace(/．/g,'.');
    if (!/^[0-9]{1,4}(\.[0-9])?$/.test(t)) return null;
    var parts = t.split('.');
    var v = Number(parts[0]) * 10 + Number(parts[1] || 0);
    return v >= minimum && v <= maximum ? v : null;
  }
  function format(q) {
    return (q / 20).toFixed(2).replace(/\.?0+$/, '');
  }
  function clearFlags() {
    inputs.forEach(function (el) { el.removeAttribute('aria-invalid'); });
  }
  function hideResult() {
    out('result').hidden = true;
    out('waiting').hidden = false;
  }
  function failure(text, indexes, move) {
    hideResult();
    indexes.forEach(function (i) { inputs[i].setAttribute('aria-invalid','true'); });
    status.textContent = text;
    status.className = 'status error';
    if (move) inputs[indexes[0]].focus();
  }
  function graphic(id, x, y, w, h, scale, ox, oy) {
    var r = out(id);
    r.setAttribute('x', String(ox + (x * scale)));
    r.setAttribute('y', String(oy + (y * scale)));
    r.setAttribute('width', String(w * scale));
    r.setAttribute('height', String(h * scale));
  }
  function calculate(move) {
    clearFlags();
    var p = inputs.map(function (el, i) {
      return inputDec(el.value, i === 5 ? 0 : 1, i === 4 ? 1000 : 20000);
    });
    var bad = [];
    p.forEach(function (v, i) { if (v === null) bad.push(i); });
    if (bad.length) {
      var i = bad[0];
      return failure(LABELS[i] + '：填 ' + (i === 5 ? '0 至 2000' : i === 4 ? '0.1 至 100' : '0.1 至 2000') + ' 毫米，最多一位小数。', bad, move);
    }

    var bw = p[0], bh = p[1], aw = p[2], ah = p[3], lip = p[4], extra = p[5];
    if (aw > bw || ah > bh) {
      return failure('纸画比卡纸外尺寸大。请重新量尺寸；别用缩小开窗来掩盖装不下。', aw > bw ? [2] : [3], move);
    }
    if (aw <= 2 * lip || ah <= 2 * lip) {
      return failure('压边太宽，开窗没有正面积。请减小每边压住的宽度。', [4], move);
    }
    if (extra > bh - ah) {
      return failure('下边留得太多，纸画会上移超出上缘；下边最多多留 ' + format(2 * (bh - ah)) + ' mm。', [5], move);
    }

    var ww = 2 * (aw - 2 * lip);
    var wh = 2 * (ah - 2 * lip);
    var px = bw - aw;
    var py = bh - ah - extra;
    var left = px + 2 * lip;
    var top = py + 2 * lip;
    var right = left;
    var bottom = top + 2 * extra;

    out('opening').textContent = format(ww) + ' × ' + format(wh);
    [['left',left],['top',top],['right',right],['bottom',bottom]].forEach(function (pair) {
      out(pair[0]).textContent = format(pair[1]) + ' mm';
    });
    out('cut-note').textContent = '从外左上角量：向右 ' + format(left) + ' mm、向下 ' + format(top) + ' mm，是开窗左上角。';
    var edge = px === 0 || py === 0;
    out('fit-note').textContent = edge ? '有纸边刚好贴到卡纸外缘，未留装入余量；请量实物再决定。' : '';
    out('fit-note').hidden = !edge;
    var scale = Math.min(212/(2*bw), 222/(2*bh));
    var ox = (240 - 2*bw*scale)/2, oy = (260 - 2*bh*scale)/2;
    graphic('visual-board', 0, 0, 2*bw, 2*bh, scale, ox, oy);
    graphic('visual-paper', px, py, 2*aw, 2*ah, scale, ox, oy);
    graphic('visual-window', left, top, ww, wh, scale, ox, oy);
    out('result').hidden = false;
    out('waiting').hidden = true;
    status.className = 'status';
    status.textContent = '开窗 ' + format(ww) + ' × ' + format(wh) + ' mm，尺寸图已更新。';
  }
  out('measure-form').addEventListener('submit', function (e) {
    e.preventDefault();
    calculate(true);
  });
  out('example').addEventListener('click', function () {
    inputs.forEach(function (el, i) { el.value = DEMO[i]; });
    calculate(false);
  });
  inputs.forEach(function (el) {
    el.addEventListener('input', function () {
      clearFlags();
      hideResult();
      status.className = 'status';
      status.textContent = '尺寸已更改，点「算开窗」更新。';
    });
  });
  calculate(false);
  inputs.concat([out('calculate'),out('example')]).forEach(function (el) { el.disabled = false; });
}());
