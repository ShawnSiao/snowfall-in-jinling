in vec2 uv;
in float z;
uniform sampler2D plate;
uniform sampler2D subject;
uniform float time;
uniform float lit;
uniform vec4 cue;
uniform vec4 mark;
uniform vec2 viewport;
uniform int scene;
#ifdef GL_ES
uniform sampler2D wake;
uniform bool guiding;
#endif
out vec4 color;
float hash(vec2 a) {
    vec3 q=fract(a.xyx*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
void main(){
    vec2 u=uv, screen=gl_FragCoord.xy/viewport;
    vec2 d=(screen-mark.xy)*vec2(2.,1.);
    float wave=cue.x;
    float arrival, floorMask=0.,ripple=0.,water=0.;
    if(scene==0){
        arrival=clamp(1.-abs(u.x-.50)*2.-.44*z,0.,.95);
        floorMask=1.-smoothstep(.0,.29,u.y);
    }else if(scene==1){
        arrival=u.x*.89+u.y*.12-.05*sin(u.y*13.+u.x*17.);
    }else if(scene==2){
        water=1.-smoothstep(.366,.401,u.y);
        float t=time;
        float y=u.y*226.+.84*sin(146.*u.y-1.4*t+u.x*15.);
        ripple=(.45*sin(y+u.x*14.+t*2.6)+.35*sin(1.8*y-u.x*24.+t*1.42)+.28*cos(3.*y+u.x*44.-t*2.4));
        u+=vec2(.0025*ripple,.00135*sin(y+1.7*t+u.x*22.))*water;
        arrival=.01+.48*u.x+.68*(1.-abs(u.x-.50)*2.)+.1*cos(8.*u.x);
    }else if(scene==3){
        arrival=clamp((.96-u.x)*.58+u.y*.43+.068*sin(u.x*13.),.0,.96);
    }else{
        vec2 delta=(u-vec2(.365,.119))*vec2(1.24,1.10);
        arrival=length(delta)*1.02+.037*sin(u.y*19.-u.x*14.)+.016*cos(u.x*45.+u.y*23.);
    }
    vec2 j=u*vec2(48.,24.);
    vec2 b=floor(j), h=smoothstep(0.,1.,fract(j));
    float jitter=mix(mix(hash(b),hash(b+vec2(1,0)),h.x),mix(hash(b+vec2(0,1)),hash(b+1.),h.x),h.y);
    float on=smoothstep(-.105,.115,wave*1.38-.12-arrival-.09*jitter);
    #ifdef GL_ES
    if(guiding)on=texture(wake,vec2(screen.x,1.-screen.y)).r;
#endif
    vec3 original=texture(plate,u,cue.y).rgb;
    float hot=smoothstep(.0,.29,original.r-original.b+.048);
    float l=dot(original,vec3(.26,.63,.11));
    vec3 cold=mix(original,vec3(.60,.77,1.)*(.045+.265*l),hot);
    float dim=scene==0?.49:(scene==4?.57:.69);
    vec3 light=original*vec3(1.09,1.01,.98);
    float pulse=1.+.045*sin(time*4.1+41.*u.x+5.*jitter)+.018*cos(time*8.+jitter*55.);
    light+=hot*vec3(.26,.10,.01)*pulse*max(.0,l-.09);
    // Keep the sky still while the windows ignite. Ceiling of snow stays moonlit.
    float floorLight=(scene>2?.77:.59);
    vec3 stone=original*mix(vec3(.82,.96,1.02),vec3(1.),.26*on);
    vec3 base=mix(stone*floorLight,mix(cold*vec3(.89,.96,1.07)*dim,light,on),max(hot,.06+.07*z));
    base+=vec3(.32,.163,.045)*(1.-hot)*max(0.,on-.18)*.17*max(z,.13);
    base+=hot*on*vec3(.14,.041,.0)*pulse;
    // Bounce light measured in the windows' local neighbourhood
    float lvl=scene==4?3.15:4.5;
    vec3 blur=textureLod(plate,u,lvl+cue.y*.41).rgb;
    float ember=max(0.,blur.r-blur.b+.027);
    base+=vec3(1.,.405,.087)*on*ember*.50;
    if(scene==4 || scene==3){
        // Project the illuminated windows back into the ice haze and neighbouring snow.
        float neighbourhood=textureLod(plate,u,3.67).r-textureLod(plate,u,3.67).b;
        float aureole=smoothstep(-.104,.19,neighbourhood)*smoothstep(.15,.8,z+.18);
        base+=vec3(.31,.138,.038)*aureole*on;
        base+=vec3(.14,.055,.014)*(1.-abs(2.*on-1.))*max(hot,aureole);
    }
    float radius=.036+mark.z*.92;
    base+=lit*vec3(.99,.414,.117)*exp(-2.55*length(d)/radius)*(.30+.75*z)*smoothstep(0.,.02,mark.z);
    float reflected=max(water,floorMask);
    if(reflected>.005 && mark.z>.005 && (time>4.8 || time<0.)){
        vec2 refl=vec2(screen.x+.016*ripple,2.*(.292+.023*sin(time*.7))-screen.y+.017*ripple);
        vec4 f=textureLod(subject,clamp(refl,.0001,.9999),2.35);
        if(refl.y>.99)f*=0.;
        base+=reflected*f.rgb*(.42+.22*ripple)*smoothstep(4.8,6.1,time);
        base+=vec3(1.,.35,.04)*exp(-abs(d.x+.02*ripple)*12./max(mark.z,.06))*.15*reflected*lit;
    }
    if(time<0.||time>=54.){
        base*=.29+.39*smoothstep(.11,.91,screen.x);
    }
    color=vec4(max(base,vec3(.0)),1.);
}
