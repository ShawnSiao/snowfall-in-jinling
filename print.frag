in vec2 uv;
uniform sampler2D film;
uniform sampler2D title;
uniform float time;
uniform vec2 viewport;
out vec4 color;
float noise(vec2 xy){
    vec3 q=fract(vec3(xy.xyx)*.1031);
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
void main(){
    vec2 p=uv-.5;
    float fade= time<0.?1.:smoothstep(.0,.42,time)*(1.-smoothstep(59.,60.,time));
    float bias=log2(viewport.x/1920.);
    vec3 c=texture(film,uv).rgb;
    // Negative unsharp mask & optical halation in the warm band
    vec3 narrow=textureLod(film,uv,1.35).rgb;
    vec3 wide=textureLod(film,uv,3.2+bias).rgb;
    vec3 halo=textureLod(film,uv,5.9+bias).rgb;
    vec3 soft=textureLod(film,uv,7.1+bias).rgb;
    vec3 glows=max(wide-vec3(.38,.24,.14),vec3(0.))*.26+max(halo-.16,vec3(0.))*.22;
    c+=glows*vec3(1.14,.92,.65)+vec3(.18,.075,.012)*max(.0,soft.r-soft.b);
    c+=.068*(c-narrow);
    float sat=dot(c,vec3(.24,.65,.11));
    c=mix(vec3(sat),c,.93);
    c=clamp(c*.977,0.,1.2);
    c+=vec3(.004,.014,.023)*(1.-smoothstep(.02,.48,sat));
    c=1.-(1.-min(c,.76))*exp(-max(c-.76,vec3(0.))*4.1);
    c*=1.-.43*dot(p,p);
    if(time>=54.){
        vec4 type=texture(title,uv);
        c=mix(c,type.rgb,smoothstep(54.36,55.7,time)*type.a);
    }
    float g=noise(gl_FragCoord.xy+vec2(17.,23.)*floor(time*24.));
    color=vec4((c+(g-.5)*(.016+.019*sat))*fade,1.);
}
