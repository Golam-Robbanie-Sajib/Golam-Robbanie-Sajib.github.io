(function(){"use strict";var p=document.documentElement,h=document.getElementById("scene");if(!h)return;var e=h.getContext("webgl2",{alpha:!1,antialias:!1,depth:!1,stencil:!1,powerPreference:"low-power"});if(!e)return;var F=Math.min(window.innerWidth,window.innerHeight)<600&&window.innerWidth<900,x=window.matchMedia("(prefers-reduced-motion: reduce)"),oe=`#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0.,1.);}`,ae=`#version 300 es
precision highp float;
out vec4 frag;
uniform vec2 uRes; uniform float uT, uZoom, uCoast, uMid, uFar, uShore, uRoad, uCloud, uFront, uSpeed, uSpin, uCarX, uLift, uGust;
uniform vec3 uZen, uMidS, uHor, uKey, uAmb, uRim, uHaze, uSunC; uniform float uLamp, uStars, uHazeK, uExp; uniform vec2 uSun; uniform float uMoon;
uniform sampler2D tCloud, tFar, tMid, tCoast, tShore, tRoad, tFront, tCar, tShadow;
const float YW = .420;                                   /* the waterline, in screen heights from the bottom */
const vec3 LAMP = vec3(1.55, .92, .42);
float hash(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
vec3 lin(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
vec4 tap(sampler2D t, vec2 uv, out vec3 d){
  if (uv.y < 0. || uv.y > 1.) { d = vec3(0); return vec4(0); }
  float h = float(textureSize(t, 0).y)*.5, v = clamp(1.-uv.y, .75/h, 1.-.75/h)*.5;
  vec4 c = textureLod(t, vec2(uv.x, v), 0.); d = textureLod(t, vec2(uv.x, v+.5), 0.).rgb; d *= d; c.rgb = lin(c.rgb); return c;
}
vec3 lit(vec3 c, vec3 d, float key, float rim, float lamp){ return c*(uAmb+uKey*d.r*4.*key)+uRim*d.g*rim+LAMP*d.b*uLamp*lamp; }
void over(inout vec3 col, vec3 c, float a){ col = mix(col, c, a); }
vec3 sky(vec2 q){
  float h = clamp((q.y-YW)/.58, 0., 1.);
  vec3 c = mix(uHor, uMidS, smoothstep(0., .34, h)); c = mix(c, uZen, smoothstep(.22, 1., h));
  vec2 s = q-uSun; float r = length(s);
  c += uSunC*mix(exp(-r*r*9.)*.20+exp(-r*5.)*.18+exp(-r*16.)*.5, exp(-r*7.)*.10+exp(-r*22.)*.12, uMoon);
  float disc = smoothstep(.0385, .0368, r); vec3 face = uSunC*mix(3.2, .92-.22*noise(s*46.+3.)-.12*noise(s*110.), uMoon);
  c = mix(c, face, disc*step(YW-.05, q.y));
  if (uStars > .01) { vec2 g = q*78.; vec2 i = floor(g); float n = hash(i); vec2 o = vec2(hash(i+7.1), hash(i+3.7))*.7+.15; float tw = .65+.35*sin(uT*(1.+n*2.)+n*60.); c += uStars*smoothstep(.955, 1., n)*smoothstep(.10, .0, length(fract(g)-o))*tw*smoothstep(.02, .3, h)*(1.-disc)*1.3; }
  return c;
}
vec3 back(vec2 q, float detail){
  vec3 col = sky(q), d; vec4 c;
  c = tap(tCloud, vec2((q.x+uCloud)/3.9, (q.y-YW-.02)/.60), d);
  { vec3 k = uKey*(d.r*1.02)+uAmb*c.rgb*1.05+uRim*d.g*.62; k = mix(k, uHaze, .16+.26*smoothstep(.62, .40, q.y)); over(col, k, smoothstep(.02, .95, c.a)*.96); }
  c = tap(tFar, vec2((q.x+uFar)/4.5, (q.y-.371)/.516), d);
  { vec3 k = lit(c.rgb, d, .30, .5, 0.); float hz = clamp(uHazeK*(.86-.55*smoothstep(YW, YW+.22, q.y)), 0., 1.); over(col, mix(k, uHaze, hz), c.a); }
  c = tap(tMid, vec2((q.x+uMid)/4.1, (q.y-.374)/.400), d);
  { vec3 k = lit(c.rgb, d, .34, .8, 0.); float hz = clamp(uHazeK*(.52-.40*smoothstep(YW, YW+.12, q.y)), 0., 1.); over(col, mix(k, uHaze, hz), c.a); }
  return col;
}
void coast(inout vec3 col, vec2 q){
  vec3 d; vec4 c = tap(tCoast, vec2((q.x+uCoast)/6.4, (q.y-.363)/.422), d);
  vec3 k = lit(c.rgb, d, .32, .8, 1.25); float hz = clamp(uHazeK*(.24-.12*smoothstep(YW, YW+.2, q.y)), 0., 1.); over(col, mix(k, uHaze, hz)+LAMP*d.b*uLamp*.5, c.a);
}
void main(){
  vec2 q = gl_FragCoord.xy/uRes.y; q.y = q.y/uZoom+uLift; q.x /= uZoom;
  vec3 col, d; vec4 c;
  if (q.y >= YW) { col = back(q, 1.); coast(col, q); }
  else {
    /* the sea: a rippled mirror of everything above it */
    float dep = YW-q.y, per = 1./(dep+.012);
    vec2 w = vec2((q.x+uCoast)*per*.55, per*1.25); float n = noise(w*vec2(1., 2.2)+vec2(uT*.35, uT*.9))-.5, n2 = noise(w*vec2(2.6, 5.)+vec2(-uT*.5, uT*1.5))-.5;
    float rip = n*.65+n2*.45; vec2 m = vec2(q.x+rip*dep*.55, 2.*YW-q.y+dep*.35+abs(rip)*dep*1.9);
    col = back(m, 0.); vec3 b = col; coast(b, m); col = b;
    float fr = mix(.80, .46, smoothstep(0., .11, dep)); vec3 body = mix(vec3(.012, .085, .125), uHaze*vec3(.18, .42, .50), .42)*(.35+dot(uAmb, vec3(.6)))+uKey*vec3(.004, .035, .04);
    col = mix(body, col, fr); float glit = smoothstep(.16, .52, rip)*exp(-pow((q.x-uSun.x)*(4.5-dep*9.), 2.)); col += uSunC*glit*(.9-.35*uMoon)*smoothstep(0., .02, dep);
    col += (uKey*.10+uAmb*.05)*smoothstep(.30, .55, rip)*smoothstep(.0, .05, dep);
    coast(col, q);
  }
  /* the near shore: palms, trees, grass, with a breath of wind */
  if (q.y < .60 && q.y > .19) {
    float v = (q.y-.208)/.3613; float sw = sin(uT*1.15+(q.x+uShore)*5.)*.55+sin(uT*2.3+(q.x+uShore)*11.)*.25; float bend = max(0., v-.34); 
    c = tap(tShore, vec2((q.x+uShore+sw*uGust*bend*bend*.020)/3.7, v), d); over(col, mix(lit(c.rgb, d, .36, 1., 0.), uHaze, uHazeK*.07), c.a);
  }
  /* the road */
  float fog = 0.;
  if (q.y < .57) {
    float v = (q.y-.02)/.545; vec3 dd; vec4 cc; c = vec4(0); d = vec3(0); float bl = clamp(uSpeed*.010, 0., .028);
    if (v < .010) v = .036;
    for (int i = 0; i < 4; i++) { cc = tap(tRoad, vec2((q.x+uRoad+(float(i)-1.5)*bl)/4.555, v), dd); c += vec4(cc.rgb*cc.a, cc.a)*.25; d += dd*cc.a*.25; }
    vec3 rc = c.rgb/max(c.a, .001), rd = d/max(c.a, .001); vec3 k = lit(rc, rd, .36, .55, 1.); over(col, k, c.a);
    /* lamp heads bloom at night */
    float lx = fract((q.x+uRoad)/4.555*2.)-.5; vec2 lp = vec2(lx*2.2775, q.y-.4495); col += LAMP*uLamp*(.020/(dot(lp, lp)*70.+.03))*.28;
  }
  /* the car: sun shadow, soft contact shadow, body, turning wheels, lights */
  float cw = .615; vec2 cu = vec2((q.x-uCarX)/cw+.5, 0.); float gy = .0785; cu.y = (q.y-gy)/(cw*.2375)+.0283;
  if (cu.x > -.45 && cu.x < 1.5 && cu.y > -.6 && cu.y < 1.1) {
    vec2 su = vec2((cu.x-.5)*.8+.5, 1.-((cu.y-.0283)*.2375*.8/.3+.253));
    if (all(greaterThan(su, vec2(0.))) && all(lessThan(su, vec2(1.)))) { vec3 s = texture(tShadow, su).rgb; float kl = dot(uKey, vec3(.33)); col *= 1.-s.r*.78; col *= 1.-s.g*.50*clamp(kl*1.4, 0., 1.)*(1.-s.r); }
    /* head light on the asphalt */
    vec2 hb = vec2(cu.x-1.18, (cu.y-.02)*.36); col += col*LAMP*uLamp*5.5*exp(-dot(hb*vec2(3.6, 17.), hb*vec2(3.6, 17.)))*step(.9, cu.x+.2);
    vec2 rb = vec2(cu.x+.03, (cu.y-.0)*.34); col += vec3(.55, .02, .03)*uLamp*.16*exp(-dot(rb*vec2(8., 18.), rb*vec2(8., 18.)));
    vec2 uv = cu; vec4 cs = vec4(0); vec3 ds;
    for (int k = 0; k < 2; k++) {
      vec2 ce = k == 0 ? vec2(.14758, .28629) : vec2(.77256, .28629); vec2 r = (cu-ce)/vec2(.0625, .2595); float rr = length(r);
      if (rr < .955) { int N = uSpeed > .6 ? 7 : 1; float arc = clamp(uSpeed*.16, 0., .62); vec4 acc = vec4(0);
        for (int i = 0; i < 7; i++) { if (i >= N) break; float a = uSpin+(N > 1 ? (float(i)/6.-.5)*arc : 0.); float sa = sin(a), ca = cos(a); vec2 rt = vec2(ca*r.x-sa*r.y, sa*r.x+ca*r.y); vec3 t_; acc += tap(tCar, ce+rt*vec2(.0625, .2595), t_); }
        cs = acc/float(N); uv = cu; }
    }
    c = tap(tCar, uv, ds); if (cs.a > 0.) c.rgb = cs.rgb;
    float ph = fract((uCarX+uRoad)/4.555*2.)-.5; float pass = exp(-pow((ph*2.2775-(cu.x-.5)*cw)*3.4, 2.));
    vec3 k = c.rgb*(uAmb*(1.12+uLamp*.55)+uKey*ds.r*4.*.36)+uRim*ds.g*1.1; k += c.rgb*LAMP*uLamp*(.10+.95*pass)*(.35+.65*smoothstep(.1, .9, cu.y)); k += (cu.x < .3 ? vec3(1.6, .06, .05)*(.55+.45*step(.5, fract(uT*1.6))) : vec3(1.3, 1.35, 1.5))*ds.b*(.35+uLamp*1.4);
    over(col, k, c.a);
  }
  /* out-of-focus grass right at the lens */
  { float v = (q.y+.030)/.200; if (v < 1.) { float s = sin(uT*1.4+(q.x+uFront)*3.)*uGust*v*v*.012; c = tap(tFront, vec2((q.x+uFront+s)/4.545, max(v, .01)), d); over(col, lit(c.rgb, d, .30, .7, 0.)*.82, c.a); } }
  /* film response, then a grain fine enough to hide banding */
  col *= uExp; col = (col*(2.51*col+.03))/(col*(2.43*col+.59)+.14); col = pow(clamp(col, 0., 1.), vec3(1./2.2)); col += (hash(gl_FragCoord.xy+fract(uT)*61.)-.5)/160.;
  frag = vec4(col, 1.);
}`;function O(t,a){var o=e.createShader(t);return e.shaderSource(o,a),e.compileShader(o),o}var m=e.createProgram();e.attachShader(m,O(e.VERTEX_SHADER,oe));var Z=O(e.FRAGMENT_SHADER,ae);if(e.attachShader(m,Z),e.linkProgram(m),!e.getProgramParameter(m,e.LINK_STATUS)){console.warn("scene:",e.getShaderInfoLog(Z));return}e.useProgram(m),e.bindBuffer(e.ARRAY_BUFFER,e.createBuffer()),e.bufferData(e.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),e.STATIC_DRAW),e.enableVertexAttribArray(0),e.bindAttribLocation(m,0,"p"),e.vertexAttribPointer(e.getAttribLocation(m,"p"),2,e.FLOAT,!1,0,0);var V={};function r(t){return V[t]||(V[t]=e.getUniformLocation(m,t))}var j=[["tCloud","clouds",1],["tFar","far",2],["tMid","mid",1],["tCoast","coast",2],["tShore","shore",1],["tRoad","road",1],["tFront","front",1],["tCar","car",0],["tShadow","shadow",0]],re=j.length,J=!1;j.forEach(function(t,a){var o=new Image;o.decoding="async",o.onload=function(){var c=e.createTexture();e.activeTexture(e.TEXTURE0+a),e.bindTexture(e.TEXTURE_2D,c),e.pixelStorei(e.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),e.pixelStorei(e.UNPACK_COLORSPACE_CONVERSION_WEBGL,e.NONE),e.texImage2D(e.TEXTURE_2D,0,e.RGBA,e.RGBA,e.UNSIGNED_BYTE,o),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_MIN_FILTER,e.LINEAR),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_MAG_FILTER,e.LINEAR),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_S,t[2]===1?e.REPEAT:t[2]===2?e.MIRRORED_REPEAT:e.CLAMP_TO_EDGE),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_T,e.CLAMP_TO_EDGE),e.uniform1i(r(t[0]),a),--re===0&&!J&&se()},o.onerror=function(){J=!0},o.src="assets/img/scene/"+t[1]+(F&&t[1]!=="shadow"?"-s":"")+".avif"});var A=[{zen:[.13,.4,.86],mids:[.4,.7,.95],hor:[.86,.94,.98],key:[1.3,1.16,.92],amb:[.44,.54,.68],rim:[.1,.1,.08],haze:[.7,.84,.94],sun:[1,.93,.78],pos:[.92,.9],lamp:0,stars:0,hz:.8,exp:.86,moon:0},{zen:[.06,.29,.8],mids:[.24,.58,.93],hor:[.72,.89,.98],key:[1.46,1.34,1.1],amb:[.42,.53,.68],rim:[.12,.12,.1],haze:[.56,.77,.92],sun:[1,.95,.84],pos:[.8,1.02],lamp:0,stars:0,hz:.66,exp:.86,moon:0},{zen:[.13,.15,.44],mids:[.92,.3,.3],hor:[1.55,.62,.14],key:[.42,.17,.08],amb:[.31,.25,.43],rim:[2.7,1.12,.36],haze:[1.02,.42,.22],sun:[1.9,.9,.3],pos:[.585,.64],lamp:.3,stars:0,hz:.62,exp:.88,moon:0},{zen:[.018,.034,.17],mids:[.13,.1,.3],hor:[.92,.27,.3],key:[.02,.02,.05],amb:[.105,.105,.25],rim:[.55,.2,.32],haze:[.26,.13,.27],sun:[.9,.3,.3],pos:[.6,.33],lamp:.85,stars:.35,hz:.62,exp:1,moon:0},{zen:[.003,.01,.05],mids:[.008,.036,.105],hor:[.022,.125,.19],key:[.03,.055,.105],amb:[.03,.054,.12],rim:[.12,.2,.34],haze:[.018,.075,.135],sun:[.8,.9,1],pos:[.8,.8],lamp:1,stars:1,hz:.55,exp:1.18,moon:1}];function ce(t,a,o){return typeof t=="number"?t+(a-t)*o:t.map(function(c,s){return c+(a[s]-c)*o})}function S(t){return t*t*(3-2*t)}var T=0,q=0,w=1,M=1,g=[0,1],L=[],n=-1,z=0,b=0,de=0,H=0,C=0,ie=0,y=!1,_=0,Q=0,$=0,Y=p.getAttribute("data-theme")==="dark",ne=0,W=1,U=0,D=0;function I(){for(var t=window.scrollY,a=g.length-1,o=0;o<a;o++)if(t<=g[o+1]||o===a-1)return Math.max(0,Math.min(1,(o+(t-g[o])/Math.max(1,g[o+1]-g[o]))/a));return 0}function ee(){var t=window.scrollY,a=window.innerHeight;return L.some(function(o){return t+a>o[0]&&t<o[1]})}function N(t){var a=(Y?.9+.1*t:t)*(A.length-1),o=Math.min(A.length-2,Math.floor(a)),c=a-o,s=A[o],u=A[o+1],f=w<.8;function i(k,ve){return ce(s[k],u[k],ve?S(c):c)}var d=i("pos"),l=0,R=i("sun");if(o===3){l=c>.35?1:0,d=l?[.8,.52+.28*S((c-.35)/.65)]:[.6,.33];var P=l?Math.min(1,(c-.35)/.25):1-c/.35;R=(l?u.sun:s.sun).map(function(k){return k*P})}var G=w/M,fe=f?.72:d[0];e.uniform2f(r("uSun"),G*fe,d[1]+(f&&!l&&d[1]>.7?.1*(d[1]-.7)/.3:0)),e.uniform1f(r("uMoon"),l),e.uniform3fv(r("uSunC"),R),e.uniform3fv(r("uZen"),i("zen")),e.uniform3fv(r("uMidS"),i("mids")),e.uniform3fv(r("uHor"),i("hor")),e.uniform3fv(r("uKey"),i("key")),e.uniform3fv(r("uAmb"),i("amb")),e.uniform3fv(r("uRim"),i("rim")),e.uniform3fv(r("uHaze"),i("haze")),e.uniform1f(r("uLamp"),i("lamp")),e.uniform1f(r("uStars"),i("stars")),e.uniform1f(r("uHazeK"),i("hz")),e.uniform1f(r("uExp"),i("exp"));var le=f?.5:.66,me=G*(f?.5:.665)+Math.min(.05,b*.006)+Q,B=t*46+z;e.uniform1f(r("uCoast"),1.3+4.5*t-G*le-(f?.02:.13)*S(Math.max(0,(t-.8)/.2))),e.uniform1f(r("uMid"),1.1+t*1.9),e.uniform1f(r("uFar"),.15+t*.8),e.uniform1f(r("uCloud"),.35+t*1+_*.0045),e.uniform1f(r("uShore"),.72+t*13+z*.3),e.uniform1f(r("uRoad"),B%4.555),e.uniform1f(r("uFront"),(t*88+z*1.9)%4.545),e.uniform1f(r("uSpeed"),b),e.uniform1f(r("uSpin"),B*13/.36%(Math.PI*2)),e.uniform1f(r("uCarX"),me),e.uniform1f(r("uT"),_),e.uniform1f(r("uGust"),1),e.uniform2f(r("uRes"),T,q),e.uniform1f(r("uZoom"),M),e.uniform1f(r("uLift"),-(f?.05:0)-$*S(Math.max(0,Math.min(1,(t-.86)/.14)))),e.drawArrays(e.TRIANGLES,0,3),p.style.setProperty("--world-p",t.toFixed(4)),ie=B}function te(t){C=0;var a=t-H,o=Math.min(.05,a/1e3||.016);H=t,c&&++ne>50&&a>4&&a<400&&(D++,U+=a>26?1:0,D>=45&&(U>26&&W>.5&&(W*=.78,E()),D=U=0));var c=ee(),s=x.matches||y||!c,u=I();ue(c)&&E(),(n<0||x.matches)&&(n=u);var f=n;n+=(u-n)*(1-Math.exp(-o*6.5)),Math.abs(u-n)<4e-5&&(n=u),s||(_+=o,z+=o*.62,Q=Math.sin(_*.5)*.01);var i=s&&f===n?0:Math.abs(n-f)*46/o+(s?0:.62);b+=(i-b)*(1-Math.exp(-o*5)),x.matches&&(b=0),N(n),!document.hidden&&(!s||n!==u||b>.01)&&(C=requestAnimationFrame(te))}function v(){!C&&X&&(H=performance.now(),C=requestAnimationFrame(te))}var K=!1;function ue(t){var a=F&&!t;return a===K?!1:(K=a,!0)}function E(){var t=document.documentElement.scrollHeight-window.innerHeight,a=[0];L=[],[].forEach.call(document.querySelectorAll(".beat"),function(l){a.push(Math.min(t,l.getBoundingClientRect().top+window.scrollY))}),a.push(t),g=a,[].forEach.call(document.querySelectorAll(".hero,.beat,.contact"),function(l){var R=l.getBoundingClientRect(),P=R.top+window.scrollY;L.push([P-160,P+R.height+160])}),L.push([t-200,t+9999]);var o=h.clientWidth,c=h.clientHeight;w=o/c,M=w<.8?.86:w<1.25?.92:1;var s=document.querySelector(".foot");$=s?Math.min(.2,s.offsetHeight/c*.92)/M:0;var u=Math.min(window.devicePixelRatio||1,F?1.6:1.5),f=Math.sqrt(26e5/Math.max(1,o*c));u=K?.16:Math.min(u,f)*W;var i=Math.round(o*u),d=Math.round(c*u);(i!==T||d!==q)&&(T=h.width=i,q=h.height=d,e.viewport(0,0,T,q))}var X=!1;function se(){new MutationObserver(function(){var a=p.getAttribute("data-theme")==="dark";a!==Y&&(Y=a,v())}).observe(p,{attributes:!0,attributeFilter:["data-theme"]}),X=!0,E(),n=I(),N(n),p.classList.add("world-on"),v(),window.addEventListener("scroll",v,{passive:!0}),window.addEventListener("resize",function(){E(),ee()&&N(n<0?I():n),v()}),document.addEventListener("visibilitychange",v),"ResizeObserver"in window&&new ResizeObserver(function(){E(),v()}).observe(document.body),x.addEventListener&&x.addEventListener("change",v);var t=document.getElementById("motion");t&&!x.matches&&(t.hidden=!1,t.addEventListener("click",function(){y=!y,t.setAttribute("aria-pressed",String(y)),t.lastElementChild.textContent=y?"Play motion":"Pause motion",t.classList.toggle("is-paused",y),v()}))}h.addEventListener("webglcontextlost",function(t){t.preventDefault(),p.classList.remove("world-on"),X=!1})})();
