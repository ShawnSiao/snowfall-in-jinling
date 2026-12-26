in vec3 surface;
in vec3 ns;
in vec3 pattern;
in vec3 world;
uniform float time;
uniform float lit;
uniform vec3 eye;
out vec4 color;
float hash21(vec2 p){
    vec3 u=fract(p.xyx*vec3(.1031,.1030,.0973));
    u+=dot(u,u.yzx+33.33);
    return fract((u.x+u.y)*u.z);
}
float field(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash21(i),hash21(i+vec2(1,0)),f.x),
               mix(hash21(i+vec2(0,1)),hash21(i+vec2(1)),f.x),f.y);
}
float vein(vec2 a){
    float n=field(a)*.54+field(a*2.14)*.26+field(a*4.7)*.15+field(a*9.)*.05;
    return 1.-smoothstep(.0,.049,abs(n-.48));
}
float sat(float v){return clamp(v,0.,1.);}
// The bamboo sits just under the vellum. Thin splints imprint a sharp
// umbra and the wider hoops produce a soft stain in the transmitted light.
float hoopShadow(float x,float angle){
    float c=cos(angle);
    float w=x-.003*sin(3.*angle+.8)+.006*c*c;
    float broad=min(abs(w-.068),abs(w-.186));
    broad=min(broad,min(abs(w+.052),abs(w-.454)));
    float neck=w+.020*c*c;
    broad=min(broad,min(abs(neck-.289),abs(neck-.392)));
    float narrow=abs(sin(8.*angle))*.0132;
    return .36*exp(-16500.*broad*broad)+.36*exp(-302000.*broad*broad)
          +.24*exp(-52800.*narrow*narrow)+.074*exp(-1250.*broad*broad);
}
void main(){
    vec3 p=surface,n=normalize(ns),v=normalize(eye-world);
    n*=dot(n,v)<0.?-1.:1.;
    vec3 light=normalize(vec3(.71,1.,.47));
    float shine=clamp(dot(n,normalize(v+light)),0.,1.);
    float lambert=max(0.,dot(light,n));
    float facing=sat(dot(n,v));
    float fres=pow(1.-facing,3.);
    float fire=sat(lit)*(.981+.016*sin(time*11.47)+.009*sin(time*17.3));
    float core=exp(-14.*(p.x-.15)*(p.x-.15)-24.*p.y*p.y);
    float bulb=.54+.46*core;
    vec2 uv=pattern.xy;
    int id=int(pattern.z+.5);
    vec2 paper=p.xy+.58*p.z*vec2(-.43,1.);
    // Sub-pixel fibres disappear at aerial scales instead of aliasing.
    float footprint=length(fwidth(paper));
    float detail=1.-smoothstep(.0005,.0035,footprint);
    float haze=field(paper*41.);
    float grain=mix(.5,field(paper*1230.),detail);
    float crease=vein(paper*112.+haze*3.);
    float fold=vein(paper*37.+haze*2.+grain*.09);
    float fiber=mix(.5,field(paper*vec2(193.,1710.)+haze*16.),detail);
    float dust=(grain-.5)*.19+(fiber-.5)*.134+(haze-.5)*.139+.118*crease+.092*fold;
    vec3 scarlet=vec3(.78,.095,.038), rice=vec3(1.,.823,.484), c=scarlet;
    vec3 base=vec3(0);
    if(id==0){
        // Curved repeats in shell coordinates, with mottled stippling
        // and ink bleeding towards the lower tips of each painted scale.
        float lat=sin(uv.y);

        vec2 xy=vec2(p.x,uv.y*.112);
        float flow=field(xy*16.5);
        float wrinkle=field(xy*vec2(31.,193.)+flow*3.5);
        float tension=sin(821.*xy.y+68.*xy.x+18.*flow+2.1*haze);
        float tear=field(vec2(xy.x*153.,xy.y*642.)+fold*.19+wrinkle*6.);
        float fray=.23*(wrinkle-.5)+.13*(tear-.5)+.32*(flow-.5);
        float stretch=.048+.021*smoothstep(-.14,.23,p.x);
        vec2 q=vec2(p.x/stretch,uv.y*10./3.14159265);
        q.x+=.27*(flow-.5)+.07*(haze-.5)+.018*(grain-.5);
        q.y+=.31*(field(xy*12.+4.1)-.5)+.10*sin(34.*p.x+uv.y*2.)+.023*(wrinkle-.5);
        float row=floor(q.y);
        float across=q.x+.5*mod(row,2.)+.25*hash21(vec2(row,1.));
        float t=fract(q.y)-.5;
        float arc=1.14*sqrt(max(0.,.296-t*t));
        float k=across+arc;
        float cell=hash21(vec2(floor(k),row));
        float cut=fract(k);
        float edge=1.-smoothstep(.028,.126,min(cut,1.-cut)+.088*fray);
        float body=smoothstep(.0,.22+.38*cell,cut+.23*fray+.08*crease);
        float fade=(1.-smoothstep(.13+.12*cell,.49,abs(t)+.27*fray));
        float ink=body*fade;
        // Diluted cinnabar along an uneven brush tip; tiny skips expose
        // the warm fibres. The belly remains unpainted rice paper.
        float broken=field(q*vec2(8.,51.)+2.4*flow);
        float skips=smoothstep(.46,.89,broken)*smoothstep(.13,.46,cut)*fade;
        float lip=1.-smoothstep(.012,.098,abs(cut-.22+fray*.34));
        float belly=1.-smoothstep(-.76,.09,lat+.23*fray);
        float gill=smoothstep(.226,.291,p.x+.032*pow(abs(cos(uv.y)),3.)+.018*fray);
        float wash=.05+.25*(flow-.5)+.54*fray+.095*skips-.25*lat;
        float pale=sat(wash+(.68+.22*cell)*ink+.11*lip+.66*belly+.15*fold);
        pale=mix(pale,.21+.68*belly+.19*sat((p.x-.401)*17.)+.23*fray,gill);
        c=mix(vec3(.65,.055,.022),rice,pale);
        c*=1.-.26*edge*(1.-gill)*(1.-.79*belly);
        c=mix(c,vec3(1.,.53,.145),smoothstep(.84,.99,cut+.18*fray)*.24*(1.-gill));
        float ribs=hoopShadow(p.x,uv.y);
        vec2 d=vec2(p.x-.35,p.y-.035);
        c*=.49+.51*smoothstep(.053,.080,length(d));
        float crumple=1.+.079*tension*(1.-flow)+.29*(wrinkle-.5)+.09*(tear-.5);
        c*=(.974+.77*dust+.063*sin(51.*uv.x+uv.y*2.)-.34*ribs)*crumple;
        c*=.90+.10*smoothstep(.243,.266,p.x+.041*cos(uv.y)*cos(uv.y)*cos(uv.y));
        c+=vec3(.12,.045,.014)*smoothstep(.69,.82,grain)*ink;
        base=c*(.16+.375*lambert)+.081*pow(shine,24.)+fres*vec3(.125,.098,.08);
        c=base+fire*bulb*c*vec3(1.27,.99,.775)*(1.-.47*ribs)*(1.-.19*smoothstep(.45,.96,lat))*(.63+.37*facing)+fire*vec3(.08,.022,.003);
    }else if(id>=6 && id<=8){
        float t=uv.x,s=uv.y;
        float stripe=sin(50.265*s+1.8*haze+t*1.4+1.1*fold);
        float lightness=-.18+.106*stripe+.21*sin(10.*s+3.*t)+.22*crease+.14*fold+.62*t;
        c=mix(vec3(.67,.038,.009),rice,sat(lightness));
        c*=.83+.08*stripe+1.25*dust+.11*abs(cos(25.132*s));
        c*=.94-.17*pow(t,3.);
        c*=.19+.205*lambert+fire*(.225+.64*(1.-t));
        c+=fire*vec3(.16,.108,.034)*(1.-smoothstep(.05,.8,t));
        c=mix(c,vec3(.25,.14,.091)+.18*crease,.59*smoothstep(.42,.98,t));
        c+=vec3(.13,.094,.079)*fres+fire*vec3(.084,.018,.002);
    }else if(id==4){
        vec3 r=reflect(-v,n);
        float f=pow(sat(dot(r,normalize(vec3(.23,.72,.8)))),90.);
        float dotLight=pow(sat(dot(r,normalize(vec3(.22,.57,.8)))),1250.);
        c=vec3(.022,.012,.009)+.024*lambert+vec3(.042,.008,.002)*fire;
        // A reflected amber flame and the soft blue strip of a window.
        c+=f*vec3(.89,.61,.26)+dotLight+pow(shine,380.)*.56;
        float rim=pow(1.-facing,1.8);
        c+=rim*vec3(.19,.067,.004)*(.58+.27*sin(uv.x*39.)+.26*fiber);
        float pane=(1.-smoothstep(.025,.047,abs(r.x+.51)))*smoothstep(.09,.57,r.y);
        c+=vec3(.22,.28,.29)*pane*.45;
        c+=vec3(.14,.17,.2)*(.84*fres+.32*smoothstep(.42,.86,r.y));
    }else{
        float hot=pow(shine,37.);
        if(id==1 || id==11)c=vec3(.38,.062,.018);
        if(id==2)c=vec3(.53,.244,.090);
        if(id==3)c=vec3(.83,.487,.146);
        if(id==5)c=vec3(.81,.109,.028);
        if(id==9)c=vec3(.69,.231,.031)*(.89+.10*sin(uv.x*77.)+.16*grain);
        if(id==10)c=vec3(.77,.115,.035);
        float gloss=(id==3 || id==9) ? .78 : .215;
        c*=1.+dust+.043*sin(uv.x*276.+uv.y*4.);
        c*=.23+.50*lambert+.47*bulb*fire;
        c+=vec3(1.,.78,.49)*(hot*gloss*.63+.15*fres+.21*pow(shine,8.)*gloss);
    }
    color=vec4(clamp(c,0.,1.),1.);
}
