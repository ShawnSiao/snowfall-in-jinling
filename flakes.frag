in vec2 coord;
in vec4 tint;
out vec4 color;
void main(){
    float r=dot(coord,coord);
    color=vec4(tint.rgb,tint.a*(1.-smoothstep(.07,1.,r)));
}