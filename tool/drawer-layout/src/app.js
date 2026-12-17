(function () {
  'use strict';

  // All lengths are integer millimeters. A band is a full row of identical
  // rectangles of one orientation; rows can mix. No diagonal or arbitrary packing.
  function strips(W,D,A,B,g,canRotate,sideways) {
    var near=W+g, far=D+g;
    var per=[Math.floor(near/(A+g)), canRotate ? Math.floor(near/(B+g)) : 0];
    var step=[B+g,A+g];
    var maxA=per[0] ? Math.floor(far/step[0]) : 0;
    var best={count:0, groups:[0,0], per:per, sizes:[[A,B],[B,A]], sideways:sideways};
    for (var a=0;a<=maxA;a++) {
      var b=per[1] ? Math.floor((far-a*step[0])/step[1]) : 0;
      var count=a*per[0]+b*per[1];
      if (count>best.count || (count===best.count && a>best.groups[0])) {
        best.count=count;
        best.groups=[a,b];
      }
    }
    return best;
  }
  function pack(w,d,bw,bd,g,e,rotate) {
    var W=w-2*e, D=d-2*e;
    if (W<=0 || D<=0) return {count:0, baseline:0, reason:'edge'};
    var baseline=Math.floor((W+g)/(bw+g))*Math.floor((D+g)/(bd+g));
    var main=strips(W,D,bw,bd,g,rotate,false);
    var alt=rotate ? strips(D,W,bd,bw,g,true,true) : main;
    var best=alt.count>main.count?alt:main;
    best.baseline=baseline;
    best.reason=best.count ? '' : 'size';
    return best;
  }

  var $=function (id) {return document.getElementById(id);};
  var ids=['dw','dd','bw','bd','gap','edge'];
  function toMM(raw) {
    var s=raw.trim().replace(/[０-９]/g,function(c){return String(c.charCodeAt(0)-65296);}).replace(/．/g,'.');
    if (!/^([0-9]{1,3})(\.[0-9])?$/.test(s)) return null;
    var p=s.split('.');
    return Number(p[0])*10+(p.length===2 ? Number(p[1]) : 0);
  }
  function cm(n) {
    return String(Math.floor(n/10)) + (n%10 ? '.'+String(n%10) : '');
  }
  function node(tag,attrs,where) {
    // Build user geometry using numeric attributes and fixed colors only.
    var NS='http'+'://www.w3.org/2000/svg';
    var n=document.createElementNS(NS,tag);
    Object.keys(attrs).forEach(function(k){n.setAttribute(k,attrs[k]);});
    where.appendChild(n);
    return n;
  }
  function show(out, values) {
    var w=values[0], d=values[1], bw=values[2], bd=values[3], g=values[4], e=values[5];
    $('result').hidden=false;
    $('pending').hidden=true;
    $('count').textContent=out.count ? '排出 '+out.count+' 只' : '这套尺寸排不下';
    $('baseline').textContent='只顺放 '+out.baseline+' 只';
    $('visual').hidden=!out.count;
    if (!out.count) {
      $('why').textContent=out.reason==='edge'?'四边留空后没有可用平面，检查边距或抽屉尺寸。':'在当前边距与朝向设置下，一只都放不下。请核对净宽、净深、盒子外径，也可勾选旋转再试。';
      return;
    }
    var figure=$('layout'), bands=$('bands'), legends=$('legend'), inks=['#b9cea4','#efb980'];
    while(figure.firstChild) figure.removeChild(figure.firstChild);
    bands.textContent=''; legends.textContent='';
    var simplified=out.count>200;
    var rail='净宽 '+cm(w)+' cm × 净深 '+cm(d)+' cm';
    $('rail').textContent=rail;
    figure.setAttribute('viewBox','0 0 '+w+' '+d);
    figure.setAttribute('aria-label',rail+'，排出 '+out.count+' 只'+(simplified?'，超过 200 只仅画区域':''));
    $('plotWrap').style.width=(w>d?100:Math.max(12,w/d*100))+'%';
    var space={x:e,y:e,width:w-2*e,height:d-2*e,fill:'#fdf9e9'};
    node('rect',{x:0,y:0,width:w,height:d,fill:'#cfc8b8'},figure);
    node('rect',space,figure);
    var head=e;
    for (var k=0;k<2;k++) {
      var groups=out.groups[k], across=out.per[k], s=out.sizes[k];
      if(!groups) continue;
      var label=k?'转向':'顺放';
      var line=document.createElement('li');
      line.textContent=label+'：'+(out.sideways?groups+' 列，每列 '+across+' 只':groups+' 排，每排 '+across+' 只');
      bands.appendChild(line);
      var swatch=document.createElement('span');
      swatch.className=k?'turned':'straight';swatch.textContent=label;legends.appendChild(swatch);
      var stroke=String(Math.max(.3,Math.min(6,Math.min(w,d)/170)));
      if(simplified){
        var ow=across*s[0]+(across-1)*g, od=groups*s[1]+(groups-1)*g;
        node('rect',{x:out.sideways?head:e,y:out.sideways?e:head,width:out.sideways?od:ow,
          height:out.sideways?ow:od,fill:inks[k],stroke:'#5d7055','stroke-width':stroke},figure);
        head+=od+g;
      } else {
        for(var row=0;row<groups;row++) {
          for(var j=0;j<across;j++){
            var a=e+j*(s[0]+g);
            node('rect',{x:out.sideways?head:a,y:out.sideways?a:head,width:out.sideways?s[1]:s[0],
              height:out.sideways?s[0]:s[1],fill:inks[k],stroke:'#5d7055','stroke-width':stroke},figure);
          }
          head+=s[1]+g;
        }
      }
    }
    var empty=document.createElement('span');
    empty.textContent='空余';empty.className='room';legends.appendChild(empty);
    var cover=Math.round(out.count*bw*bd/w/d*1000)/10;
    $('why').textContent='占抽屉底面积约 '+cover+'%。'+
      (out.count>out.baseline?'比只顺放多 '+(out.count-out.baseline)+' 只。':'未比只顺放多。')+
      (simplified?' 盒子太多，图里只画分区。':'')+' 这是按整排行列试排的一种结果，不代表任意拼法的极限。';
  }

  function resetError(id) {
    var input=$(id), hint=$(id+'-err');
    hint.hidden=true;hint.textContent='';
    input.removeAttribute('aria-invalid');input.removeAttribute('aria-describedby');
  }
  function calculate(focus) {
    var bad, values=ids.map(function (id,i) {
      resetError(id);
      var field=$(id), hint=$(id+'-err'), mm=toMM(field.value), zero=i>=4;
      if (mm===null||mm<(zero?0:10)||mm>(zero?50:2000)) {
        field.setAttribute('aria-invalid','true');field.setAttribute('aria-describedby',hint.id);
        hint.textContent=(zero?'填 0–5 cm':'填 1–200 cm')+'，最多 1 位小数。';
        hint.hidden=false;
        if (!bad) bad=field;
      }
      return mm;
    });
    if (bad) {
      $('pending').hidden=false;$('pending').textContent='核对标记的尺寸，再计算。';
      $('result').hidden=true;
      if (focus) bad.focus();
      return;
    }
    var args=values.concat($('rotate').checked);
    show(pack.apply(null,args),values);
  }
  function changed() {
    $('result').hidden=true;$('pending').hidden=false;$('pending').textContent='尺寸有改动，点「算一算」更新排版。';
  }
  ids.forEach(function(id){
    $(id).addEventListener('input',function(){resetError(id);changed();});
    $(id).addEventListener('keydown',function(e){
      if (e.key==='Enter' && !e.isComposing && e.keyCode!==229) {e.preventDefault();calculate(true);}
    });
  });
  $('rotate').addEventListener('change',changed);
  $('calc').onclick=function(){calculate(true);};
  $('sample').onclick=function () {
    var initial=['40','32','12','8','0.5','0'];
    ids.forEach(function(id,i){$(id).value=initial[i];});
    $('rotate').checked=true;calculate(false);
  };
  $('editor').hidden=false;$('fallback').hidden=true;
  calculate(false);
}());
