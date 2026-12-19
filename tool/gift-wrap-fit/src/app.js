(function () {
  'use strict';
  var keys=['l','w','h','x','y','s','f'];
  var example=['20','12','6','42','30','3','0'];
  var $=function(id){return document.getElementById(id);};
  var plans=[], selected=0;
  var controls=$('options').querySelectorAll('button');

  // Quantities are integer mm. Keep the box's top face facing up. Only
  // compare straight wraps: two fold-end orientations and two paper axes.
  function better(a,b) {
    if(a.deficit!==b.deficit) return a.deficit<b.deficit;
    if(a.area!==b.area) return a.area<b.area;
    return !a.rotated && b.rotated;
  }
  function arrangements(boxL,boxW,h,pw,ph,seam,extra,allowed) {
    var flap=Math.ceil(2*h/3)+extra;
    return [[boxL,boxW],[boxW,boxL]].map(function(p){
      var ends=p[0]+2*flap;
      var wrap=2*(p[1]+h)+seam;
      function candidate(turned) {
        var x=turned?wrap:ends, y=turned?ends:wrap;
        var lackX=Math.max(0,x-pw),lackY=Math.max(0,y-ph);
        return {x:x,y:y,pw:pw,ph:ph,end:p[0],face:p[1],high:h,seam:seam,flap:flap,
          ends:ends,wrap:wrap,rotated:turned,deficit:lackX+lackY,area:x*y};
      }
      var basic=candidate(false), rot=candidate(true);
      return allowed && better(rot,basic)?rot:basic;
    });
  }
  function mm(raw) {
    var s=raw.trim().replace(/[０-９]/g,function(c){return String(c.charCodeAt(0)-65296);}).replace(/．/g,'.');
    if(!/^[0-9]{1,3}(\.[0-9])?$/.test(s)) return null;
    var p=s.split('.');
    return Number(p[0])*10+Number(p[1]||0);
  }
  function cm(n){
    return String(Math.floor(n/10))+(n%10?'.'+String(n%10):'');
  }
  function clear(id){
    var input=$(id), err=$(id+'-e');
    input.removeAttribute('aria-invalid');
    input.removeAttribute('aria-describedby');
    err.hidden=true;
    err.textContent='';
  }
  function balance(n) {
    return n<0?'缺 '+cm(-n)+' cm':'余 '+cm(n)+' cm';
  }
  function view(a) {
    $('results').hidden=false;$('notice').hidden=true;
    $('kind').textContent=selected?'折口在盒宽两端':'折口在盒长两端';
    $('status').textContent=a.deficit?'这张纸不够':'这张纸够用';
    $('turn').textContent=a.rotated?'转纸 90°':'不转纸';
    $('cut').textContent='按纸原横 × 竖：'+(a.deficit?'需要 ':'裁 ')+cm(a.x)+' × '+cm(a.y)+' cm';
    $('left').textContent='纸横边'+balance(a.pw-a.x)+'；纸竖边'+balance(a.ph-a.y)+'。'+
      (a.deficit?' 试另一种包法，或换尺寸够的纸。':' 裁前拿实物对齐试折。');
    $('cut').setAttribute('data-size',a.x+','+a.y);
    var line=$('strip'), list=$('parts');
    line.textContent='';list.textContent='';
    var parts=[a.face,a.high,a.face,a.high,a.seam];
    var labels=['顶面','侧面','底面','另一侧','搭接'];
    var classes=['topview','side','topview','side','join'];
    parts.forEach(function(v,k){
      if(v>0){
        var block=document.createElement('span');
        block.className=classes[k]; block.style.width=(v/a.wrap*100)+'%';
        block.setAttribute('title',labels[k]+' '+cm(v)+' cm');
        line.appendChild(block);
      }
      var li=document.createElement('li');
      li.textContent=labels[k]+' '+cm(v)+' cm';
      list.appendChild(li);
    });
    $('flaps').textContent='绕圈共 '+cm(a.wrap)+' cm；沿盒边 '+cm(a.end)+' cm，左右每端各留 '+cm(a.flap)+' cm。';
    Array.prototype.forEach.call(controls,function(b,k){
      b.setAttribute('aria-pressed',String(k===selected));
    });
  }
  function calculate(focusError) {
    var first=null;
    var all=keys.map(function(id,i){
      clear(id);
      var x=mm($(id).value), lo=i===5?5:(i===6?0:10), hi=i<3?1500:(i<5?3000:200);
      if(x===null || x<lo || x>hi){
        var err=$(id+'-e');
        $(id).setAttribute('aria-invalid','true');$(id).setAttribute('aria-describedby',err.id);
        if(!first) first=$(id);
        err.textContent='填 '+cm(lo)+'–'+cm(hi)+'，最多 1 位小数。';
        err.hidden=false;
      }
      return x;
    });
    if(first){
      $('results').hidden=true;
      $('notice').hidden=false;
      $('notice').textContent='先检查标出的尺寸。';
      plans=[];
      if(focusError) first.focus();
      return;
    }
    plans=arrangements.apply(null,all.concat($('rotate').checked));
    selected=better(plans[1],plans[0])?1:0;
    view(plans[selected]);
  }
  function edited(){
    plans=[];
    $('results').hidden=true;$('notice').hidden=false;
    $('notice').textContent='数据已改，点「算一算」更新。';
  }
  keys.forEach(function(id){
    $(id).addEventListener('input',function(){clear(id);edited();});
    $(id).addEventListener('keydown',function(e){
      if(e.key==='Enter' && !e.isComposing && e.keyCode!==229){e.preventDefault();calculate(true);}
    });
  });
  $('rotate').addEventListener('change',edited);
  Array.prototype.forEach.call(controls,function(b,k){
    b.onclick=function(){if(plans[k]){selected=k;view(plans[k]);}};
  });
  $('demo').onclick=function(){
    keys.forEach(function(id,k){$(id).value=example[k];});
    $('rotate').checked=true;
    calculate(false);
  };
  $('calc').onclick=function(){calculate(true);};
  $('inputs').hidden=false;
  $('fallback').hidden=true;
  calculate(false);
}());
