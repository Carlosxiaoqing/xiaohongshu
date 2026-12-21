(function(){
  'use strict';
  var $=function(x){return document.getElementById(x);};
  var presets=[['#657E72','#E8EFE7'],['#777777','#FFFFFF'],['#000000','#FFFFFF'],['#EBD9AA','#273C45']];
  var map=[];
  for(var i=0;i<256;i++){
    var x=i/255;
    map.push(x<=0.04045?x/12.92:Math.pow((x+0.055)/1.055,2.4));
  }
  function parse(s){
    var v=s.trim().replace(/^#/,'').toUpperCase();
    if(/^[\dA-F]{3}$/.test(v))v=v.split('').map(function(c){return c+c;}).join('');
    if(!/^[\dA-F]{6}$/.test(v))return null;
    return [parseInt(v.slice(0,2),16),parseInt(v.slice(2,4),16),parseInt(v.slice(4,6),16)];
  }
  function hex(rgb){
    return '#'+rgb.map(function(v){return ('0'+v.toString(16)).slice(-2).toUpperCase();}).join('');
  }
  function lum(a){
    return map[a[0]]*0.2126+map[a[1]]*0.7152+map[a[2]]*0.0722;
  }
  function score(a,b){
    return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05);
  }
  function seek(ink,back){
    var best=null;
    [0,255].forEach(function(end){
      for(var i=1;i<=255;i++){
        var rgb=ink.map(function(v){return Math.floor((v*(255-i)+end*i)/255+0.5);});
        var ratio=score(lum(rgb),back);
        if(ratio<4.5)continue;
        var dist=rgb.reduce(function(sum,v,k){return sum+(v-ink[k])*(v-ink[k]);},0);
        if(!best || dist<best.dist)best={rgb:rgb,ratio:ratio,dist:dist};
        break;
      }
    });
    return best;
  }
  function field(id){
    var f=$(id), err=$(id+'-error'), v=parse(f.value);
    err.hidden=!!v;
    err.textContent=v?'':'填 3 或 6 位 HEX，不含透明度。';
    if(v){f.removeAttribute('aria-invalid');f.removeAttribute('aria-describedby');}
    else {f.setAttribute('aria-invalid','true');f.setAttribute('aria-describedby',err.id);}
    return v;
  }
  function state(id,good){
    $(id).textContent=good?'达到':'未达到';
    $(id).className=good?'pass':'';
    $(id).setAttribute('data-ok',good?'1':'0');
  }
  function update(){
    var ink=field('fg'),back=field('bg');
    var valid=!!(ink&&back);
    $('invalid').hidden=valid;
    $('stale').hidden=valid;
    $('results').hidden=!valid;
    $('swap').disabled=!valid;
    if(!valid){$('fix').hidden=true;return;}
    $('preview').style.color=hex(ink);
    $('preview').style.backgroundColor=hex(back);
    var backLum=lum(back),ratio=score(lum(ink),backLum);
    $('ratio').textContent=ratio.toFixed(3)+' : 1';
    $('ratio').setAttribute('data-exact',String(ratio));
    state('normal',ratio>=4.5);
    state('large',ratio>=3);
    $('hint').textContent=ratio>=4.5?'达到普通文字参考线':(ratio>=3?'只达到大字参考线':'低于两条参考线');
    $('hint').className='badge'+(ratio>=4.5?' pass':'');
    var a=ratio<4.5?seek(ink,backLum):null;
    $('fix').hidden=!a;
    if(a){
      var color=hex(a.rgb);
      $('chip').style.backgroundColor=color;
      $('candidate').textContent=color;
      $('candidate-ratio').textContent='新对比 '+a.ratio.toFixed(3)+' : 1';
    }
  }
  function words(){
    $('hero').textContent=$('phrase').value.slice(0,32).trim() || '让标题更清楚';
  }
  function example(n){
    $('fg').value=presets[n][0];
    $('bg').value=presets[n][1];
    update();
  }
  Array.prototype.forEach.call($('tool').querySelectorAll('button[data-k]'),function(b){
    b.onclick=function(){example(Number(b.getAttribute('data-k')));};
  });
  ['fg','bg'].forEach(function(k){
    $(k).addEventListener('input',update);
    $(k).addEventListener('blur',function(){var p=parse($(k).value);if(p)$(k).value=hex(p);});
  });
  $('phrase').addEventListener('input',words);
  $('swap').onclick=function(){
    var t=parse($('fg').value),b=parse($('bg').value);
    if(!t||!b)return;
    $('fg').value=hex(b);$('bg').value=hex(t);update();
  };
  $('apply').onclick=function(){
    if($('fix').hidden)return;
    $('fg').value=$('candidate').textContent;update();
    $('fg').focus();
  };
  $('thumb').onclick=function(){
    var next=$('thumb').getAttribute('aria-pressed')!=='true';
    $('thumb').setAttribute('aria-pressed',String(next));
    $('thumb').textContent=next?'回到大预览':'看缩略图';
    $('preview').className=next?'preview thumb':'preview';
  };
  words();update();
  $('fallback').hidden=true;
  $('tool').hidden=false;
}());
