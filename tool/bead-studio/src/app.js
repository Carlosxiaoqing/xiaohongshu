(function () {
  'use strict';
  var themes = [
    ['桃子乌龙', [['奶杏','#ffedc8'],['蜜桃','#ff997e'],['薄荷','#87bfae'],['樱桃','#b92b43'],['琥珀','#eda347']]],
    ['海盐汽水', [['云白','#e8f7f7'],['晴蓝','#7ab4f6'],['青柠','#c8d76d'],['海蓝','#265797'],['浅湾','#61c7bf']]],
    ['晚风紫藤', [['淡粉','#f9dbeb'],['紫藤','#b091df'],['丁香','#e880a9'],['夜紫','#675294'],['月光','#fbecbc']]],
    ['山野抹茶', [['米白','#f5e8cb'],['青苔','#989b55'],['栗棕','#aa6540'],['松针','#286053'],['蜜橘','#ffa148']]]
  ];
  var motif = [3,0,1,1,4,0,2,0,1,1,3,0,4,2,0,1,3,1,0,2,4,0,1,1];
  var state = { wrist:15, ease:1, diameter:8, theme:0, beads:[], pos:0 };
  var historyStack = [], draft, timer;
  function el(id) { return document.getElementById(id); }
  function put(id, value) { el(id).textContent = value; }
  function btn(id, fn) { el(id).addEventListener('click', fn); }
  function add(parent, tag, cls, label) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (label !== undefined) node.textContent = label;
    parent.appendChild(node);
    return node;
  }
  function count(s) { return Math.ceil(10 * (s.wrist + s.ease) / s.diameter + Math.PI); }
  function measure(s) { return ((count(s) - Math.PI) * s.diameter / 10).toFixed(1); }
  function copy(s) {
    return { wrist:s.wrist, ease:s.ease, diameter:s.diameter, theme:s.theme, pos:s.pos, beads:s.beads.slice() };
  }
  function save() {
    if (historyStack.length >= 60) historyStack.shift();
    historyStack.push(copy(state));
  }
  function flash(msg) {
    clearTimeout(timer); put('toast', msg); el('toast').hidden = false;
    timer = setTimeout(function () { el('toast').hidden = true; }, 1800);
  }
  function resize(s) {
    var n = count(s);
    while (s.beads.length < n) s.beads.push(motif[s.beads.length % motif.length]);
    s.beads.length = n; s.pos = Math.min(n - 1, s.pos);
  }
  function screen(id, focus) {
    ['studio','sizing','card','toast'].forEach(function (key) { el(key).hidden = (key !== id); });
    el(focus).focus(); window.scrollTo(0, 0);
  }
  function colors() { return themes[state.theme][1]; }
  function paint(node, tone) { node.style.backgroundColor = tone[1]; }
  function select(i) {
    var n = state.beads.length;
    state.pos = (i + n) % n;
    var active = state.beads[state.pos];
    put('position', '第 ' + (state.pos + 1) + ' 颗 · ' + colors()[active][0]);
    Array.prototype.forEach.call(el('beads').children, function (b, j) {
      b.setAttribute('aria-pressed', String(j === state.pos));
    });
    Array.prototype.forEach.call(el('palette').children, function (b, j) {
      b.setAttribute('aria-pressed', String(j === active));
    });
  }
  function render() {
    put('size', '手围 ' + state.wrist + ' cm  ›');
    put('themeName', themes[state.theme][0]);
    put('summary', state.beads.length + ' 颗 · ' + state.diameter + ' mm');
    put('estimate', '估算内周 ' + measure(state) + ' cm');
    el('undo').disabled = historyStack.length === 0;
    el('beads').textContent = '';
    var n = state.beads.length;
    var radius = 0.432;
    var d = 200 * radius * Math.sin(Math.PI / n) * 0.98;
    state.beads.forEach(function (color, i) {
      var a = i * 2 * Math.PI / n;
      var bead = add(el('beads'), 'button', 'unit');
      bead.style.left = (50 + 100 * radius * Math.sin(a)) + '%';
      bead.style.top = (50 - 100 * radius * Math.cos(a)) + '%';
      bead.style.width = bead.style.height = d + '%';
      bead.setAttribute('aria-label','选中第 ' + (i + 1) + ' 颗，' + colors()[color][0]);
      paint(bead, colors()[color]);
      bead.addEventListener('click', function () { select(i); });
    });
    el('themes').textContent = '';
    themes.forEach(function (theme, i) {
      var b = add(el('themes'), 'button', '', theme[0]);
      b.setAttribute('aria-pressed', String(i === state.theme));
      b.addEventListener('click', function () {
        if (state.theme === i) return;
        save(); state.theme = i; render(); el('themes').children[i].focus();
        flash('已更换整串配色，保留排法');
      });
    });
    el('palette').textContent = '';
    colors().forEach(function (c, i) {
      var b = add(el('palette'), 'button');
      paint(add(b, 'span', 'unit'), c); add(b, 'span', '', c[0]);
      b.setAttribute('aria-label', '换成' + c[0]);
      b.addEventListener('click', function () {
        if (state.beads[state.pos] !== i) {
          save(); state.beads[state.pos] = i; render();
          el('palette').children[i].focus();
        }
        select(state.pos + 1);
      });
    });
    select(state.pos);
  }
  function adjust() {
    put('wrist', draft.wrist.toFixed(1) + ' cm');
    el('minus').disabled = draft.wrist <= 12;
    el('plus').disabled = draft.wrist >= 22;
    var n = count(draft), delta = n - state.beads.length;
    put('fitCount', '建议备 ' + n + ' 颗 · 估算内周 ' + measure(draft) + ' cm');
    put('fitDetail', '手围 ' + draft.wrist + ' + 松量 ' + draft.ease + ' = 目标内周 ' + (draft.wrist + draft.ease) + ' cm');
    put('resizeNote', delta === 0 ? '保留当前排法。' : delta > 0 ? '末尾按默认花样补 ' + delta + ' 颗，可撤销。' : '将移除末尾 ' + (-delta) + ' 颗，可撤销。');
    ['diameters','ease'].forEach(function (id) {
      var key = id === 'ease' ? 'ease' : 'diameter';
      Array.prototype.forEach.call(el(id).children, function (b) {
        b.setAttribute('aria-pressed', String(Number(b.value) === draft[key]));
      });
    });
  }
  function choices(id, key, values, labels) {
    values.forEach(function (v, i) {
      var b = add(el(id), 'button', '', labels[i]); b.value = v;
      b.addEventListener('click', function () { draft[key] = v; adjust(); });
    });
  }
  function recipe() {
    put('cardTitle', themes[state.theme][0] + ' · 用料单');
    put('total', state.beads.length + ' 颗');
    put('details', '手围 ' + state.wrist + ' cm · 松量 ' + state.ease + ' cm · 珠径 ' + state.diameter + ' mm');
    el('inventory').textContent = ''; el('sequence').textContent = '';
    var counts = [0,0,0,0,0];
    state.beads.forEach(function (v) { counts[v]++; });
    colors().forEach(function (c,i) {
      if (!counts[i]) return;
      var line = add(el('inventory'), 'div', 'lineItem');
      paint(add(line, 'i', 'unit'), c);
      add(line, 'b', '', (i+1) + ' · ' + c[0]); add(line, 'i', 'dots'); add(line, 'span', '', counts[i] + ' 颗');
    });
    var row;
    state.beads.forEach(function (v, i) {
      if (i % 8 === 0) {
        row = add(el('sequence'), 'div', 'seqRow');
        add(row,'small','', (i+1) + '–' + Math.min(state.beads.length, i + 8));
      }
      var b = add(row, 'b', 'key', v+1);
      b.style.borderColor = colors()[v][1];
      b.setAttribute('aria-label','第 ' + (i+1) + ' 颗，' + colors()[v][0]);
    });
    screen('card', 'cardTitle');
  }
  btn('undo', function () {
    if (historyStack.length) { state = historyStack.pop(); render(); flash('已撤销上一步'); }
  });
  btn('prev', function () { select(state.pos - 1); });
  btn('next', function () { select(state.pos + 1); });
  btn('shuffle', function () {
    var swapped = state.beads.slice();
    for (var i = swapped.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var prev = swapped[i]; swapped[i] = swapped[j]; swapped[j] = prev;
    }
    if (swapped.join() === state.beads.join()) {
      if (swapped.every(function (v) { return v === swapped[0]; })) return flash('先试试两种颜色，再换排法');
      swapped.push(swapped.shift());
    }
    save(); state.beads = swapped; render(); flash('只换顺序，珠子数量不变');
  });
  choices('diameters','diameter',[6,8,10],['6 mm','8 mm','10 mm']);
  choices('ease','ease',[0.5,1,1.5],['+0.5 cm','+1 cm','+1.5 cm']);
  btn('size',function () { draft = copy(state); adjust(); screen('sizing','sizeTitle'); });
  btn('minus',function () { draft.wrist = Math.max(12, draft.wrist - 0.5); adjust(); });
  btn('plus',function () { draft.wrist = Math.min(22, draft.wrist + 0.5); adjust(); });
  btn('cancel',function () { screen('studio','size'); });
  btn('apply',function () {
    if (state.wrist !== draft.wrist || state.diameter !== draft.diameter || state.ease !== draft.ease) {
      save(); resize(draft); state = draft; render();
    }
    screen('studio','size');
  });
  btn('recipe', recipe);
  btn('edit',function () { screen('studio','recipe'); });
  resize(state); render(); el('studio').hidden = false; el('fallback').hidden = true;
}());

