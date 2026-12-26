in vec3 pos;
in vec3 normal;
in vec3 stuff;
uniform mat4 mvp;
uniform float time;
out vec3 surface;
out vec3 ns;
out vec3 pattern;
out vec3 world;
void main(){
    vec3 p=pos;
    float d=max(0.,.22-pos.x);
    float ph=3.45*time-7.3*d;
    float a=d*d*(.161+.023*cos(time*1.37));
    p.z+=a*sin(ph);
    p.y+=d*d*.051*sin(ph*.87+2.);
    float yaw=-(2.*a/max(d,.0001)*sin(ph)-7.3*a*cos(ph));
    p.x-=yaw*pos.z;
    // Small silk ripples travel down the two veils at staggered phases.
    float tail=smoothstep(-.70,-.14,pos.x);
    float silk=1.-tail;
    float ripple=2.19*time+pos.x*13.+pos.y*8.;
    p.y+=silk*(.025*sin(ripple)+.023*cos(1.55*time+pos.y*9.));
    p.z+=silk*.027*cos(ripple*.93);
    ns=normalize(vec3(normal.x-yaw*normal.z,normal.y,normal.z+yaw*normal.x));
    float wing=smoothstep(.04,.19,abs(pos.z))*smoothstep(.075,.21,-pos.y);
    p.z+=sign(p.z)*wing*.026*sin(3.18*time+pos.x*7.);
    float s=smoothstep(.145,.35,-p.y)*(1.-smoothstep(.018,.058,abs(p.x-.177)));
    p.x+=s*(.014*sin(time*3.27)-.031);
    p.z+=.023*s*sin(time*4.1);
    surface=pos; pattern=stuff; world=p;
    gl_Position=mvp*vec4(p,1.);
}
