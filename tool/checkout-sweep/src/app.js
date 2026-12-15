(function () {
  'use strict';

  // Extra checks are indexed by scenario. A disabled scenario never contributes
  // to either count. Its completed checks survive a toggle, but not a reset.
  var rooms = [
    ['床边', '掀开被子，看看靠墙的缝隙。', 'bed',
      ['枕下、床缝的耳机与手机', '床头插座的充电头与线', '床底、被褥里的衣物和眼镜'],
      {1:'床边的安抚巾、玩偶'}],
    ['书桌', '看一眼桌底、墙插和抽屉。', 'desk',
      ['插座上的充电器与转换头','桌面和抽屉里的个人小物','桌脚边的水杯与随身包'],
      {0:'电脑、鼠标、电源与扩展坞',2:'读卡器、充电电池和存储卡'}],
    ['浴室', '从洗手台看到门后的挂钩。', 'bath',
      ['镜柜里的眼镜、首饰与护肤品','淋浴区的洗浴用品','毛巾架与门后的衣物'],
      {1:'宝宝浴巾、洗护和水杯'}],
    ['衣柜', '拨开每个衣架，看最上层。', 'hanger',
      ['挂着的衣物和披肩','隔板与抽屉内的小件','洗衣袋、鞋盒与备用袋'],
      {0:'西装袋、会议资料和工牌'}],
    ['收纳处', '只带走自己的物品。', 'safe',
      ['保险箱里的证件与贵重物品','冰箱里的自带食品与私人物品','窗台、沙发和阳台的物品'],
      {2:'相机、镜头、三脚架与背带'}],
    ['门口', '拉上拉链，再清点一遍。', 'case',
      ['门后挂着的外套、雨伞与鞋','每人的手机、证件、钥匙与钱包','行李件数与房卡去向'],
      {}]
  ];
  var $ = function (id) { return document.getElementById(id); };
  var current = 0, done = {}, extras = [false, false, false], review = false;
  function items(n) {
    var list = rooms[n][3].map(function (text,i) { return [n + 'b' + i, text]; });
    extras.forEach(function (on,i) {
      var text = rooms[n][4][i];
      if (on && text) list.push([n + 'e' + i, text]);
    });
    return list;
  }
  function remaining(n) {
    return items(n).filter(function (item) { return !done[item[0]]; }).length;
  }
  function seek() {
    for (var offset=1;offset<=rooms.length;offset++) {
      var i = (current + offset) % rooms.length;
      if (remaining(i)) return i;
    }
    return -1;
  }
  function focusHeading(id) {
    $(id).focus();
    var r=$(id).getBoundingClientRect();
    if (r.top < 30 || r.top > window.innerHeight * 0.55) {
      window.scrollBy(0, r.top - 64);
    }
  }
  function choose(n) {
    current=n;
    review=false;
    render();
    focusHeading('zoneTitle');
  }
  var pins=rooms.map(function (r,n) {
    var b=document.createElement('button');
    b.innerHTML='<i aria-hidden="true" class="object '+r[2]+'"><i></i></i><strong>'+r[0]+'</strong><span></span>';
    b.onclick=function () { choose(n); };
    $('map').appendChild(b);
    return b;
  });
  function update() {
    var total=0, left=0, clear=0;
    pins.forEach(function (b,n) {
      var missing=remaining(n);
      total+=items(n).length;
      left+=missing;
      if (!missing) clear++;
      b.setAttribute('aria-pressed',String(n===current && !review));
      b.lastChild.textContent=missing ? String(missing) : '✓';
      b.className=missing ? '' : 'ok';
      b.setAttribute('aria-label',rooms[n][0]+(missing ? '，还剩 '+missing+' 项' : '，已查完'));
    });
    $('status').textContent=left ? '还剩 '+(rooms.length-clear)+' 处' : '六处已核对';
    $('score').textContent=(total-left)+' / '+total+' 项';
    $('filled').style.width=(total-left)/total*100+'%';
    $('count').textContent=remaining(current) ? '待查 '+remaining(current)+' 项' : '已核对';
    var target=seek();
    $('next').textContent=target===-1 ? '查看核对结果' :
      (target===current ? '本处还有未勾项目' : '去检查'+rooms[target][0]+'  →');
    $('next').disabled=target===current;
  }
  function render() {
    $('card').hidden=review;
    $('end').hidden=!review;
    $('zoneTitle').textContent=rooms[current][0];
    $('tip').textContent=rooms[current][1];
    $('checks').textContent='';
    items(current).forEach(function (item) {
      var b=document.createElement('button');
      b.setAttribute('role','checkbox');
      b.setAttribute('aria-checked',String(!!done[item[0]]));
      b.textContent=item[1];
      b.onclick=function () {
        done[item[0]]=!done[item[0]];
        b.setAttribute('aria-checked',String(done[item[0]]));
        update();
      };
      $('checks').appendChild(b);
    });
    update();
  }
  Array.prototype.forEach.call($('extras').children,function (b,n) {
    var name=b.textContent.slice(2);
    b.onclick=function () {
      extras[n]=!extras[n];
      b.setAttribute('aria-pressed',String(extras[n]));
      b.textContent=(extras[n] ? '✓ ' : '＋ ')+name;
      if (review && seek()!==-1) {
        current=seek();
        review=false;
      }
      render();
    };
  });
  $('next').onclick=function () {
    var next=seek();
    if (next===-1) {
      review=true;
      render();
      focusHeading('finished');
    } else choose(next);
  };
  $('again').onclick=function () { choose(0); };
  function confirmReset(visible) {
    $('app').hidden=visible;
    $('confirm').hidden=!visible;
    if (visible) focusHeading('ask');
    else $('restart').focus();
  }
  $('restart').onclick=function () { confirmReset(true); };
  $('cancel').onclick=function () { confirmReset(false); };
  $('reset').onclick=function () {
    done={}; current=0; review=false;
    render();
    confirmReset(false);
  };
  render();
  $('app').hidden=false;
}());
