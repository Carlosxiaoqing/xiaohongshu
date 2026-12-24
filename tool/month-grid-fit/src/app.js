(function () {
  'use strict';
  var FIRST = 1900;
  var LAST = 2199;
  var LABELS = ['日','一','二','三','四','五','六'];
  var el = function (id) { return document.getElementById(id); };
  var yearBox = el('year');
  var monthBox = el('month');
  var capBox = el('capacity');
  var monday = true;

  function yearValue(raw) {
    var value = raw.trim().replace(/[０-９]/g, function (digit) {
      return String(digit.charCodeAt(0) - 65296);
    });
    if (!/^[0-9]{4}$/.test(value)) return null;
    var y = Number(value);
    return y >= FIRST && y <= LAST ? y : null;
  }
  function dimensions(year, month, mondayStart) {
    // UTC is a neutral calendar coordinate, never a timezone conversion of a user time.
    var weekday = new Date(Date.UTC(year, month-1, 1)).getUTCDay();
    var count = new Date(Date.UTC(year, month, 0)).getUTCDate();
    var offset = (weekday + (mondayStart ? 6 : 0)) % 7;
    var used = offset + count;
    var rows = Math.ceil(used / 7);
    return {count:count,weekday:weekday,offset:offset,rows:rows,lastColumn:((used-1)%7)+1};
  }
  function status(text, error) {
    el('message').textContent = text;
    el('message').className = 'status' + (error ? ' error' : '');
  }
  function make(tag, text, theClass) {
    var node = document.createElement(tag);
    node.textContent = text;
    if (theClass) node.className = theClass;
    return node;
  }
  function fillGrid(d, cap) {
    var hdr = el('day-head');
    var body = el('day-body');
    hdr.textContent = '';
    body.textContent = '';
    var rowHead = make('th','行','axis');
    rowHead.scope='col';
    hdr.appendChild(rowHead);
    var col, day, head;
    for (col=0;col<7;col++) {
      day = (col+(monday?1:0))%7;
      head = make('th',LABELS[day]);
      head.scope='col';
      head.setAttribute('aria-label','星期'+LABELS[day]);
      hdr.appendChild(head);
    }
    for (var row=0;row<d.rows;row++) {
      var line = make('tr','',row>=cap?'overflow':'');
      var left = make('th',String(row+1),'axis');
      left.scope='row';
      left.setAttribute('aria-label','第 '+(row+1)+' 行');
      line.appendChild(left);
      for (col=0;col<7;col++) {
        day = row*7+col-d.offset+1;
        var cell, wd = (col+(monday?1:0))%7;
        if (day<1 || day>d.count){
          cell=make('td','','blank');
          cell.setAttribute('aria-label','本月空格');
        } else {
          cell=make('td',String(day),'day'+(day===1?' first':'')+(wd===0||wd===6?' weekend':''));
          cell.setAttribute('aria-label',day+' 日，星期'+LABELS[wd]+(row>=cap?'，超出预留行':''));
        }
        line.appendChild(cell);
      }
      body.appendChild(line);
    }
  }
  function render() {
    var year = yearValue(yearBox.value);
    var month = Number(monthBox.value);
    var cap = Number(capBox.value);
    el('mon').setAttribute('aria-pressed',String(monday));
    el('sun').setAttribute('aria-pressed',String(!monday));
    var valid = year!==null && month>=1 && month<=12 && cap>=4 && cap<=6;
    el('result').hidden = !valid;
    el('idle').hidden = valid;
    el('back').disabled = !valid || (year===FIRST && month===1);
    el('next').disabled = !valid || (year===LAST && month===12);
    if (!valid) {
      if (year===null) yearBox.setAttribute('aria-invalid','true');
      status('年份请填写 1900 至 2199 的四位整数。',true);
      return;
    }
    yearBox.removeAttribute('aria-invalid');
    var d = dimensions(year,month,monday);
    var alt = dimensions(year,month,!monday);
    var title = year+' 年 '+month+' 月';
    var mode = '周'+(monday?'一':'日')+'起';
    el('month-label').textContent = title;
    el('rows-needed').textContent = d.rows+' 行 × 7 列';
    el('grid-title').textContent = title+'，'+mode+'，'+d.rows+' 个日期行';
    var over = d.rows>cap;
    var verdict = el('verdict');
    verdict.className = over?'verdict over':'verdict';
    if (over) {
      var firstOverflow = cap*7-d.offset+1;
      var n = d.count-firstOverflow+1;
      verdict.textContent = '预留 '+cap+' 行，不够。第 '+(cap+1)+' 行开始放不下：'+
        (n===1?String(firstOverflow):firstOverflow+'–'+d.count)+' 日，共 '+n+' 天。';
    } else {
      verdict.textContent = '预留 '+cap+' 行，放得下。'+
        (cap===d.rows?'刚好用到第 '+cap+' 行。':'余 '+(cap-d.rows)+' 整行；表格只画实际用到的行。');
    }
    el('positions').textContent = '1 日：第 1 行、第 '+(d.offset+1)+' 列（周'+LABELS[d.weekday]+'）。'+
      d.count+' 日：第 '+d.rows+' 行、第 '+d.lastColumn+' 列。';
    el('alternative').textContent = '换成周'+(monday?'日':'一')+'起，需要 '+alt.rows+' 行，'+
      (alt.rows===d.rows?'和当前一样。':alt.rows<d.rows?'比当前少 '+(d.rows-alt.rows)+' 行。':'比当前多 '+(alt.rows-d.rows)+' 行。');
    fillGrid(d,cap);
    status(title+'，'+mode+'需要 '+d.rows+' 行。',false);
  }
  function setMonth(year, month) {
    yearBox.value=String(year);
    monthBox.value=String(month);
  }
  function step(offset) {
    var year=yearValue(yearBox.value);
    var oldMonth=Number(monthBox.value);
    if (year===null || !oldMonth) return;
    var date=new Date(Date.UTC(year,oldMonth-1+offset,1));
    var yy=date.getUTCFullYear();
    if (yy<FIRST||yy>LAST) return;
    setMonth(yy,date.getUTCMonth()+1);
    render();
  }
  function localMonth() {
    var now = new Date();
    var y = now.getFullYear();
    var m = now.getMonth()+1;
    if (!Number.isFinite(y) || y<FIRST || y>LAST) {
      status('本机日期不在支持范围，请手填年份。',true);
      return false;
    }
    setMonth(y,m);
    return true;
  }
  ['year','month','capacity','mon','sun','today','demo'].forEach(function (id) {el(id).disabled=false;});
  yearBox.addEventListener('input',render);
  monthBox.addEventListener('change',render);
  capBox.addEventListener('change',render);
  el('mon').addEventListener('click',function () { monday=true; render(); });
  el('sun').addEventListener('click',function () { monday=false; render(); });
  el('back').addEventListener('click',function () { step(-1); });
  el('next').addEventListener('click',function () { step(1); });
  el('today').addEventListener('click',function () { if(localMonth()) render(); });
  el('demo').addEventListener('click',function () { setMonth(2026,11); capBox.value='5'; monday=true; render(); });
  if (!localMonth()) setMonth(2026,11);
  render();
}());
