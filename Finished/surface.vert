#version 330
uniform mat4 vp;
in vec3 vertex;
in vec3 normal;
in vec3 material;
in float kind;
in vec2 coord;
out vec3 P;
out vec3 N;
out vec3 albedo;
out vec2 uv;
flat out int surface;
void main(){
    gl_Position=vp*vec4(vertex,1.0);
    P=vertex;N=normal;albedo=material;uv=coord;surface=int(kind+.5);
}
