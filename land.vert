in vec2 st;
uniform sampler2D relief;
uniform vec4 lens;
uniform vec2 look;
out vec2 uv;
out float z;
void main(){
    uv=st;
    z=textureLod(relief,st,0.).r;
    // Reconstruct a subdivided surface from inverse depth before moving camera
    float w=1.-z*lens.w;
    vec2 offset=lens.xy+(z-.32)*(lens.xy*.5+vec2(.012,.023)*look);
    vec2 xy=2.*(st-.5)*lens.z+2.*offset;
    gl_Position=vec4(xy,(.63-z)*w,w);
}