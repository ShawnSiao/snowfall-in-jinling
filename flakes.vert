out vec2 coord;
out vec4 tint;
uniform float time;
uniform vec2 viewport;
uniform vec4 cue,mark;
uniform float lit;
uniform vec4 tail[40];
float hash(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
void main(){
    float i=float(gl_InstanceID)+1.;
    float k=hash(i+191.),seed=hash(i+82.);
    float dep=.08+pow(k,3.)*1.14;
    float t=time*cue.w;
    float x=hash(i+169.)+.025*t+.028*sin(t*(.4+seed)+i)+.13*sin(.31*t+i)*dep;
    float y=hash(i+327.)-t*(.065+.095*seed)+.015*sin(t*1.2+7.*i);
    float distanceFactor=dep;
    vec2 p=vec2(fract(x*(.85+dep)),fract(y*(.65+.76*dep)));
    float nearBlur=smoothstep(.68,1.2,dep);
    vec2 offset=(p-mark.xy)*vec2(2.,1.);
    float heat=lit*exp(-3.7*length(offset)/(.057+mark.z));
    vec2 corner=vec2(float(gl_VertexID&1),float((gl_VertexID>>1)&1))*2.-1.;
    float radius=(.00042+dep*.00169+nearBlur*.0065)*(.65+seed*.8);
    vec2 pt=corner*vec2(.50,1.16-.16*nearBlur)*radius;
    pt.x-=pt.y*.174;
    float alpha=cue.z*mix(.115,.64,smoothstep(.05,.74,dep))*(1.-.89*nearBlur);
    alpha*=.73+.27*sin(i+t*1.5);
    tint=vec4(mix(vec3(.8,.907,1.),vec3(1.,.626,.232),heat),alpha);
    coord=corner;
    if(i>3650.){
        float phase=fract(seed+time*.633);
        float band=phase*38.;
        int sampleId=int(band);
        vec4 pulse=mix(tail[sampleId],tail[sampleId+1],fract(band));
        float a=hash(i+17.)*6.283;
        p=pulse.xy+vec2(.036*cos(a+phase*2.),.086*sin(a)+.033)*phase*sqrt(k+.14);
        p.y+=.008*sin(a+time*2.3)*phase;
        float glow=pulse.w*(1.-smoothstep(.17,1.,phase))*smoothstep(.015,.115,pulse.z);
        float star=hash(i*1.33);
        pt=corner*vec2(.50,1.)*(.0011+.0042*star*star)*(.72+pulse.z);
        tint=vec4(1.,.65+.28*star,.28+.26*star,glow*(.45+.43*cos(time*6.+i)));
    }
    gl_Position=vec4((p+pt)*2.-1.,0.,1.);
}
