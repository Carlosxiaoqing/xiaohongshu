(function(){
  'use strict';
  var $=function(id){return document.getElementById(id);};
  var letters='山水风月花云松春日木'.split('');
  var stages=['描写','临写','默写'];
  var sheet=letters.map(function(){return [[],[],[]];});
  var selected=0, stage=0, pad=$('pad'), stroke=null, pointer=null;
  var ctx=pad.getContext('2d');
  if (!ctx) {
    $('editor').textContent='当前环境无法使用手写画布，请在支持画布的环境中打开。';
    $('editor').hidden=false;
    return;
  }
  function entries(){return sheet[selected][stage];}
  function segment(c,prev,pos) {
    c.fillStyle=c.strokeStyle='#203d43';
    c.lineCap=c.lineJoin='round';
    c.lineWidth=17;
    c.beginPath();
    if (!prev) {
      c.arc(pos[0],pos[1],8.5,0,2*Math.PI);
      c.fill();
    } else {
      c.moveTo(prev[0],prev[1]);c.lineTo(pos[0],pos[1]);c.stroke();
    }
  }
  function redraw(c,lines) {
    c.clearRect(0,0,840,840);
    lines.forEach(function(line){
      line.forEach(function(p,i){segment(c,line[i-1],p);});
    });
  }
  var pool=letters.map(function(letter,i){
    var b=document.createElement('button');
    b.textContent=letter;
    b.onclick=function(){select(i);};
    $('pool').appendChild(b);
    return b;
  });
  function gap() {
    for (var i=0;i<3;i++) if(!sheet[selected][i].length) return i;
    return -1;
  }
  function update(){
    var count=entries().length;
    $('stats').textContent=count===64?'已满 64 笔':count+' 笔';
    $('undo').disabled=$('clear').disabled=!count;
    $('next').disabled=!count;
    var target=gap();
    $('next').textContent=target===-1?'并排看三遍':!count?'在格子里写一笔':'继续'+stages[target];
    pool[selected].className=target===-1?'filled':'';
  }
  function end(){
    stroke=null;
    pointer=null;
    update();
  }
  function render(){
    end();
    $('editor').hidden=false;
    $('result').hidden=true;
    $('reference').textContent=stage===1?letters[selected]:'';
    $('model').textContent=stage===0?letters[selected]:'';
    $('help').textContent=['顺着浅色的字写一遍。','看左边的字，在格里临写。','不看示字，再凭记忆写一遍。'][stage];
    $('choose').hidden=stage===2;
    Array.prototype.forEach.call($('step').children,function(b,i){
      b.setAttribute('aria-pressed',String(i===stage));
    });
    pool.forEach(function(b,i){b.setAttribute('aria-pressed',String(selected===i));});
    redraw(ctx,entries());
  }
  function select(i){
    selected=i;
    stage=0;
    render();
    window.scrollTo(0,0);
  }
  Array.prototype.forEach.call($('step').children,function(b,i){
    b.onclick=function(){stage=i;render();};
  });
  function locate(e){
    var box=pad.getBoundingClientRect();
    var x=(e.clientX-box.left)*840/box.width, y=(e.clientY-box.top)*840/box.height;
    return x>=0 && x<=840 && y>=0 && y<=840?[Math.round(x),Math.round(y)]:null;
  }
  function start(e,id){
    var p=locate(e);
    if (pointer!==null || entries().length>=64 || !p) return;
    pointer=id;
    stroke=[p];
    entries().push(stroke);
    segment(ctx,null,p);
    update();
  }
  function move(e,id){
    if(pointer!==id || !stroke) return;
    var p=locate(e), prev=stroke[stroke.length-1];
    if(!p || stroke.length>=640){end();return;}
    if(p[0]!==prev[0] || p[1]!==prev[1]){
      stroke.push(p);
      segment(ctx,prev,p);
    }
  }
  if (window.PointerEvent){
    pad.addEventListener('pointerdown',function(e){
      if(e.button!==0 || !e.isPrimary) return;
      start(e,e.pointerId);
      if(pointer===e.pointerId && pad.setPointerCapture) pad.setPointerCapture(e.pointerId);
    });
    pad.addEventListener('pointermove',function(e){move(e,e.pointerId);});
    ['pointerup','pointercancel','lostpointercapture'].forEach(function(name){
      pad.addEventListener(name,function(e){if(pointer===e.pointerId) end();});
    });
  } else {
    pad.addEventListener('touchstart',function(e){
      e.preventDefault();
      if(e.touches.length===1) start(e.touches[0],e.touches[0].identifier);
    },{passive:false});
    pad.addEventListener('touchmove',function(e){
      e.preventDefault();
      if(e.touches.length===1) move(e.touches[0],e.touches[0].identifier);
    },{passive:false});
    pad.addEventListener('touchend',end);pad.addEventListener('touchcancel',end);
    pad.addEventListener('mousedown',function(e){if(e.button===0)start(e,'mouse');});
    pad.addEventListener('mousemove',function(e){move(e,'mouse');});
    pad.addEventListener('mouseleave',end);window.addEventListener('mouseup',end);
  }
  window.addEventListener('blur',end);
  $('undo').onclick=function(){entries().pop();render();};
  $('clear').onclick=function(){sheet[selected][stage]=[];render();};
  $('next').onclick=function(){
    end();
    if(gap()!==-1){stage=gap();render();}
    else {
      $('editor').hidden=true;$('result').hidden=false;
      $('gallery').textContent='';
      ['示字'].concat(stages).forEach(function(label,i){
        var card=document.createElement('div');
        card.className='sample';
        var box=document.createElement('div');
        var ink=document.createElement(i===0?'b':'canvas');
        if(!i) ink.textContent=letters[selected];
        else {
          ink.width=ink.height=840;
          redraw(ink.getContext('2d'),sheet[selected][i-1]);
        }
        box.appendChild(ink);card.appendChild(box);
        card.appendChild(document.createTextNode(label));
        $('gallery').appendChild(card);
      });
    }
    window.scrollTo(0,0);
  };
  $('back').onclick=function(){stage=0;render();window.scrollTo(0,0);};
  $('another').onclick=function(){select((selected+1)%letters.length);};
  render();
}());
