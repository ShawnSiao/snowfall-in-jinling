in vec2 uv;
uniform sampler2D subject;
uniform vec4 mark;
uniform vec2 eyeSpot;
uniform float time;
out vec4 color;
void main(){
    vec4 f=texture(subject,uv);
    float bias=1.-smoothstep(.07,.51,mark.z);
    f=mix(f,textureLod(subject,uv,1.),.28+.36*bias);
    vec2 d=(uv-eyeSpot)*vec2(2.,1.);
    float point=exp(-pow(abs(time-2.4)*6.8,2.));
    float ring=exp(-abs(length(d)-max(0.,time-2.36)*.16)*102.)*point;
    f.rgb+=vec3(1.,.8,.41)*(point*2.*exp(-length(d)*32.)+ring*.39)*f.a;
    color=f;
}
