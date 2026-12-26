'use strict';
const $=id=>document.getElementById(id), canvas=document.querySelector('canvas'), video=document.querySelector('video');
const stage=$('stage'), mode=()=>document.body.dataset.mode, seek=$('seek');
const bytes=s=>Uint8Array.from(atob(s),v=>v.charCodeAt(0));
const f32=s=>new Float32Array(bytes(s).buffer), frames=f32(assets.motion), trails=f32(assets.sparks);
const img=(src)=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=reject;im.src=src});
function decodeFilm(){
    if(!assets.film)return;
    const parts=[];
    for(let i=0;i<assets.film.length;i+=131072)parts.push(bytes(assets.film.slice(i,i+131072)));
    $('download').href=URL.createObjectURL(new Blob(parts,{type:'video/mp4'}));assets.film=null;
}
// Lantern-inspection camera. Drag in spherical coordinates with a fixed 70 mm portrait lens.
function inspection(yaw,pitch,scale){
    const a=Math.cos(yaw),b=Math.sin(yaw),c=Math.cos(pitch),s=Math.sin(pitch),d=4.;
    const nearX=scale*d*2,nearY=nearX*2;
    return {mat:new Float32Array([
        a*nearX,b*s*nearY,1.01005*b*c,b*c,
        0,c*nearY,-1.01005*s,-s,
        b*nearX,-a*s*nearY,-1.01005*a*c,-a*c,
        0.,0.,d*1.01005-.40201,d
    ]),eye:[-b*c*d,s*d,a*c*d]};
}
async function renderer(){
    const g=canvas.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance'});
    if(!g)throw Error('WebGL 2 unavailable');
    const {width:w,height:h}=canvas;
    function program(vert,frag){
        const pg=g.createProgram();
        for (const [type,file] of [[g.VERTEX_SHADER,vert+'.vert'],[g.FRAGMENT_SHADER,frag+'.frag']]){
            const shader=g.createShader(type);
            g.shaderSource(shader,'#version 300 es\nprecision highp float;\nprecision highp int;\n'+assets.glsl[file]);
            g.compileShader(shader);
            if(!g.getShaderParameter(shader,g.COMPILE_STATUS))throw Error(file+' '+g.getShaderInfoLog(shader));
            g.attachShader(pg,shader);
        }
        g.linkProgram(pg);
        if(!g.getProgramParameter(pg,g.LINK_STATUS))throw Error(g.getProgramInfoLog(pg));
        const uniforms={};
        for(let i=0;i<g.getProgramParameter(pg,g.ACTIVE_UNIFORMS);i++){
            const {name}=g.getActiveUniform(pg,i);uniforms[name.replace('[0]','')]=g.getUniformLocation(pg,name);
        }
        return {pg,u:uniforms};
    }
    const fish=program('fish','fish'),land=program('land','land'),insert=program('quad','insert'),snow=program('flakes','flakes'),post=program('quad','print');
    function vao(shader,verts,indices,attrs){
        const array=g.createVertexArray();g.bindVertexArray(array);
        const buffer=(target,data)=>{g.bindBuffer(target,g.createBuffer());g.bufferData(target,data,g.STATIC_DRAW)};
        buffer(g.ARRAY_BUFFER,verts);buffer(g.ELEMENT_ARRAY_BUFFER,indices);
        const stride=attrs.reduce((n,a)=>n+a[1],0)*4;
        let offset=0;
        for(const [name,k] of attrs){
            const loc=g.getAttribLocation(shader.pg,name);
            if(loc>=0){g.enableVertexAttribArray(loc);g.vertexAttribPointer(loc,k,g.FLOAT,false,stride,offset)}
            offset+=k*4;
        }
        g.bindVertexArray(null);
        return ()=>{g.bindVertexArray(array);g.drawElements(g.TRIANGLES,indices.length,g.UNSIGNED_INT,0);g.bindVertexArray(null)};
    }
    const drawFish=vao(fish,f32(assets.points),new Uint32Array(bytes(assets.faces).buffer),[['pos',3],['normal',3],['stuff',3]]);
    const v=[],idx=[];
    for(let y=0;y<=128;y++)for(let x=0;x<=256;x++){
        v.push(x/256,y/128);
        const k=y*257+x;
        if(x<256&&y<128)idx.push(k,k+1,k+257,k+1,k+258,k+257);
    }
    const drawLand=vao(land,new Float32Array(v),new Uint32Array(idx),[['st',2]]);
    const T=g.TEXTURE_2D,FB=g.FRAMEBUFFER;
    function texture(im){
        const z=g.createTexture();g.bindTexture(T,z);
        g.texParameteri(T,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(T,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
        g.texParameteri(T,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
        g.texParameteri(T,g.TEXTURE_MAG_FILTER,g.LINEAR);
        if(im){
            g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);
            g.texImage2D(T,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);
        }else g.texImage2D(T,0,g.RGBA,w,h,0,g.RGBA,g.UNSIGNED_BYTE,null);
        g.generateMipmap(T);return z;
    }
    function layer(depth){
        const fb=g.createFramebuffer(),z=texture();g.bindFramebuffer(FB,fb);
        g.framebufferTexture2D(FB,g.COLOR_ATTACHMENT0,T,z,0);
        if(depth){
            const buf=g.createRenderbuffer();g.bindRenderbuffer(g.RENDERBUFFER,buf);
            g.renderbufferStorage(g.RENDERBUFFER,g.DEPTH_COMPONENT24,w,h);
            g.framebufferRenderbuffer(FB,g.DEPTH_ATTACHMENT,g.RENDERBUFFER,buf);
        }
        if(g.checkFramebufferStatus(FB)!==g.FRAMEBUFFER_COMPLETE)throw Error('Framebuffer incomplete');
        g.bindFramebuffer(FB,null);
        return {fb,z};
    }
    const [images,title]=await Promise.all([Promise.all(assets.plates.map(img)),img(assets.title)]);
    const plates=images.map(texture),titleTx=texture(title),subject=layer(true),movie=layer(false);
    const pool=document.createElement('canvas');pool.width=512;pool.height=256;
    const ctx=pool.getContext('2d',{alpha:false}),wakeTx=texture(pool);
    const bind=(unit,z,build=false)=>{g.activeTexture(g.TEXTURE0+unit);g.bindTexture(T,z);if(build)g.generateMipmap(T)};
    for(const {pg,u} of [fish,land,insert,snow,post]){
        g.useProgram(pg);
        for(const [key,unit] of Object.entries({plate:0,relief:1,subject:2,film:3,title:4,wake:5}))if(u[key])g.uniform1i(u[key],unit);
        if(u.viewport)g.uniform2f(u.viewport,w,h);
    }
    const quad=()=>g.drawArrays(g.TRIANGLES,0,3);
    return function draw(n,elapsed,inspect){
        const city=mode()==='city';
        const i=city?1270:n<0?1440:n, f=frames.subarray(i*34,i*34+34);
        const m=inspect||n<0;
        const t=city?53:inspect?elapsed:n<0?-1:n/24;
        const lit=city?1:inspect?Number($('fire').value)/100:f[9];
        const k=f[0],motion=m?elapsed*.62:t;
        if(city){
            if(resetWake){ctx.fillStyle='#000';ctx.fillRect(0,0,512,256);resetWake=false}
            const dt=Math.min(.1,Math.max(0,elapsed-lastMove));lastMove=elapsed;
            const dx=targetX-fishX,dy=targetY-fishY;
            fishX+=dx*(1-Math.exp(-3.3*dt));fishY+=dy*(1-Math.exp(-3.3*dt));
            if(Math.abs(dx)>.013)heading=dx>0?-.14:-2.96;
            facing+=(heading-facing)*(1-Math.exp(-6.*dt));
            const x=fishX*512,y=(1.-fishY)*256;
            const halo=ctx.createRadialGradient(x,y,3,x,y,68);halo.addColorStop(0,'#fff');halo.addColorStop(.56,'#ffffff83');halo.addColorStop(1,'#fff0');
            ctx.fillStyle=halo;ctx.fillRect(x-69,y-69,138,138);
            bind(5,wakeTx);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,false);
            g.texSubImage2D(T,0,0,0,g.RGBA,g.UNSIGNED_BYTE,pool);g.generateMipmap(T);
        }
        const mark=city?[fishX,fishY,.136,0]:inspect?[.5,.5,.527,0]:[f[29],f[30],f[31],0];
        const cue=inspect?[.25,4.,.45,.51]:f.subarray(5,9);
        function use(p,time){
            g.useProgram(p.pg);
            const u=p.u;
            if(u.time)g.uniform1f(u.time,time);
            if(u.lit)g.uniform1f(u.lit,lit);
            if(u.mark)g.uniform4fv(u.mark,mark);
            if(u.cue)g.uniform4fv(u.cue,cue);
            return u;
        }
        g.bindFramebuffer(FB,subject.fb);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
        if(mark[2]>.001){
            g.enable(g.DEPTH_TEST);
            let u=use(fish,motion);
            const pose=city?inspection(facing,.085*Math.cos(elapsed),.136):inspect?inspection(orbit,tilt,zoom):null;
            if(city){
                for(let n=0;n<4;n++){
                    const z=pose.mat[4*n+3];
                    pose.mat[4*n]+=(fishX*2-1)*z;
                    pose.mat[4*n+1]+=(fishY*2-1+.016*Math.sin(elapsed*2))*z;
                }
            }
            g.uniformMatrix4fv(u.mvp,false,pose?pose.mat:f.subarray(10,26));
            g.uniform3fv(u.eye,pose?pose.eye:f.subarray(26,29));drawFish();g.disable(g.DEPTH_TEST);
        }
        g.bindFramebuffer(FB,movie.fb);bind(2,subject.z,true);bind(0,plates[2*k]);bind(1,plates[2*k+1]);
        g.clearColor(.013,.021,.031,1);g.clear(g.COLOR_BUFFER_BIT);
        let u=use(land,city?53:m?-1:t);g.uniform1i(u.guiding,city?1:0);g.uniform1i(u.scene,k);g.uniform4fv(u.lens,f.subarray(1,5));
        g.uniform2f(u.look,gaze[0],gaze[1]);
        drawLand();
        g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
        u=use(insert,m?-1:t);g.uniform2fv(u.eyeSpot,f.subarray(32,34));quad();
        g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);
        u=use(snow,motion);g.uniform4fv(u.tail,trails.subarray(i*160,i*160+160));
        g.drawArraysInstanced(g.TRIANGLE_STRIP,0,4,3900);
        g.disable(g.BLEND);g.bindFramebuffer(FB,null);bind(3,movie.z,true);bind(4,titleTx);
        use(post,city?53:m?-1:t);quad();
        const err=g.getError();if(err)throw Error('WebGL '+err);
    };
}
let film,player,ready=false,zh=false,orbit=-.3,tilt=.08,zoom=.515,drag=null,quietTimer,gaze=[0,0],last=-2;
let fishX,fishY,targetX,targetY,heading,facing,lastMove,resetWake;
function resetCity(){
    fishX=targetX=.363;fishY=targetY=.18;heading=facing=-.25;resetWake=true;lastMove=0;
}
const music=new Audio(assets.audio);
const label=(en,cn)=>zh?cn:en;
const tag=(time)=>time<5?0:time<12?1:time<21?2:time<32?3:time<42?4:time<54?5:6;
const places=['The first light','Lantern Lane','Snow on the eaves','Qinhuai River','Temple bells','Ten thousand lights','Jinling'];
const names=['点睛','灯巷','雪檐','秦淮','暮钟','万家灯火','金陵'];
function reveal(){
    clearTimeout(quietTimer);document.body.classList.remove('quiet');
    if(mode()==='film'&&!player.paused)quietTimer=setTimeout(()=>document.body.classList.add('quiet'),2100);
}
function refreshLabels(){
    $('lang').textContent=zh?'EN':'中文';document.documentElement.lang=zh?'zh-CN':'en';
    $('brand').textContent=label('Nanjing · China','中国 · 南京');
    document.querySelector('#ignite span').textContent=label('Light the lantern','点亮鱼灯');
    document.querySelector('#studio span').textContent=label('Explore the lantern','细看鱼灯');
    document.querySelector('#download span').textContent=label('Save film','保存影片');
    document.querySelector('#orbitBar label span').textContent=label('Flame','烛光');
    $('return').textContent=$('back').textContent=label('Back','返回');
    $('guide').querySelector('span').textContent=label('Light the city','点亮金陵');
    $('clear').textContent=label('Start over','重新点亮');
    $('status').textContent=label('Drag to turn the lantern · Scroll to zoom','拖动旋转鱼灯 · 滚轮缩放');
    if(mode()==='city')$('status').textContent=label('Guide the fish through the city to light the windows','移动鱼灯，点亮沿途的窗户');
    $('location').textContent=(zh?names:places)[tag(player.currentTime)];
    $('studio').setAttribute('aria-label',label('Explore the lantern','细看鱼灯'));
    $('download').setAttribute('aria-label',label('Save film','保存影片'));
    $('full').setAttribute('aria-label',label('Fullscreen','全屏'));
    $('home').setAttribute('aria-label',label('Home','首页'));
    seek.setAttribute('aria-label',label('Film time','影片时间'));
    $('sound').setAttribute('aria-label',player.muted?label('Unmute','开启声音'):label('Mute','静音'));
    $('toggle').setAttribute('aria-label',player.paused?label('Play','播放'):label('Pause','暂停'));
}
function change(state){
    document.body.dataset.mode=state;last=-2;
    $('studio').hidden=state==='studio'||!film;
    $('guide').hidden=!film;
    $('status').hidden=state!=='studio'&&state!=='city';
    video.hidden=!!film||state!=='film';
    $('poster').hidden=!!film||state==='film';
    refreshLabels();reveal();
}
function playing(){
    document.querySelector('#toggle path').setAttribute('d',player.paused?'M4 2L18 10L4 18Z':'M4 2H8V18H4ZM12 2H16V18H12Z');
    refreshLabels();reveal();
}
function run(){
    if(!ready)return;
    if(mode()==='cover'){player.currentTime=0;change('film')}
    if(mode()!=='film')return;
    if(!player.paused)player.pause();else player.play().catch(e=>{if(e.name!=='AbortError'){console.error(e);playing()}});
}
function home(){player.pause();player.currentTime=0;player.loop=false;player.volume=1;change('cover')}
function jump(t){player.currentTime=Math.min(59.95,Math.max(0,t));last=-2;reveal()}
function fallback(e){
    console.warn('Video fallback',e);const value=music.currentTime;
    const now=!music.paused;music.pause();film=null;canvas.hidden=true;
    video.src=$('download').href;video.muted=music.muted;player=video;
    if(value>0)video.currentTime=value;
    if(now)video.play().catch(()=>{});
    change(mode()==='film'?'film':'cover');
}
function tick(ms){
    const inFilm=mode()==='film',t=player.currentTime;
    const frame=inFilm?Math.min(1439,Math.floor(t*24)):-1;
    const recalc=frame<0?(ms-last>40):frame!==last;
    if(recalc){
        if(film)try{film(frame,ms*.001,mode()==='studio')}catch(e){fallback(e)}
        if(inFilm){
            seek.value=String(t);seek.style.setProperty('--position',(t/60*100)+'%');
            $('time').textContent='00:'+String(Math.floor(t)).padStart(2,'0');
            $('location').textContent=(zh?names:places)[tag(t)];
        }
        last=frame<0?ms:frame;
    }
    requestAnimationFrame(tick);
}
async function boot(){
    $('brush').src=assets.brush;$('poster').src=assets.cover;
    if(innerWidth<850){canvas.width=1280;canvas.height=640}
    decodeFilm();
    player=music;
    try{film=await renderer()}catch(e){fallback(e)}
    $('loader').hidden=true;document.querySelector('header').hidden=document.querySelector('footer').hidden=false;
    for(const a of [music,video]){a.onplay=playing;a.onpause=playing;a.onended=home}
    $('lang').onclick=()=>{zh=!zh;refreshLabels()};
    $('sound').onclick=()=>{player.muted=!player.muted;
        $('speaker').setAttribute('d',player.muted?'M16 9l6 6M22 9l-6 6':'M16 8q4 4 0 8 M19 5q7 7 0 14');refreshLabels()};
    $('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
    if(!document.fullscreenEnabled)$('full').hidden=true;
    $('ignite').onclick=$('toggle').onclick=run;
    seek.oninput=()=>jump(Number(seek.value));
    $('studio').onclick=()=>{player.pause();change('studio')};
    $('return').onclick=$('back').onclick=$('home').onclick=home;
    $('guide').onclick=()=>{
        resetCity();change('city');
        music.loop=true;music.volume=.54;music.currentTime=0;
        music.play().catch(()=>{});
    };
    $('clear').onclick=resetCity;
    function aim(e){
        const box=stage.getBoundingClientRect();
        targetX=Math.min(.935,Math.max(.065,(e.clientX-box.left)/box.width));
        targetY=Math.min(.85,Math.max(.075,1-(e.clientY-box.top)/box.height));
    }
    stage.addEventListener('click',()=>{if(mode()!=='studio')run()});
    stage.onpointerdown=e=>{
        if(mode()==='city')aim(e);
        if(mode()==='studio'){stage.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,orbit,tilt]}
    };
    stage.onpointermove=e=>{
        const box=stage.getBoundingClientRect();
        if(mode()==='city')aim(e);
        gaze=[(e.clientX-box.left)/box.width-.5,.5-(e.clientY-box.top)/box.height];
        if(drag){orbit=drag[2]+(e.clientX-drag[0])*.011;tilt=Math.min(1.32,Math.max(-1.32,drag[3]+(e.clientY-drag[1])*.008))}
    };
    stage.onpointerup=stage.onpointercancel=()=>drag=null;
    stage.onwheel=e=>{if(mode()==='studio'){e.preventDefault();zoom=Math.max(.27,Math.min(.94,zoom*Math.exp(-e.deltaY*.001)))}};
    document.addEventListener('pointermove',reveal);
    document.addEventListener('pointerdown',reveal);
    document.addEventListener('keydown',e=>{
        reveal();
        if(e.key==='Escape'){home();return}
        if(mode()==='city'&&e.key.startsWith('Arrow')){
            e.preventDefault();targetX=Math.max(.07,Math.min(.93,targetX+(e.key==='ArrowRight'?.04:e.key==='ArrowLeft'?-.04:0)));
            targetY=Math.max(.07,Math.min(.85,targetY+(e.key==='ArrowUp'?.06:e.key==='ArrowDown'?-.06:0)));return;
        }
        if(e.target.matches('button,input,a'))return;
        if(e.key===' '){e.preventDefault();run()}
        if(mode()==='film'&&['ArrowLeft','ArrowRight'].includes(e.key))jump(player.currentTime+(e.key==='ArrowRight'?5:-5));
    });
    document.addEventListener('visibilitychange',()=>{
        if(document.hidden)player.pause();
        else if(mode()==='city')player.play().catch(()=>{});
    });
    canvas.addEventListener('webglcontextlost',fallback);
    ready=true;change('cover');requestAnimationFrame(tick);
}
boot().catch(e=>{console.error(e);$('loader').textContent='Could not open film · '+e.message});
