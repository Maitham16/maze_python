#version 330
in vec2 uv;
uniform sampler2D source;
uniform float time;
uniform float power;
out vec4 color;
float noise(vec2 p){return fract(sin(dot(p,vec2(42.849,11.233)))*43125.678);}
void main(){
    vec3 scene=textureLod(source,uv,0.).rgb;
    vec3 haze=vec3(0.);
    for(int i=1;i<8;i++){
        vec3 s=textureLod(source,uv,float(i)).rgb;
        haze+=max(vec3(0.),s-.38)*(.032+.008*float(i));
    }
    vec2 p=uv-.5;
    float v=clamp(1.03-1.28*dot(p,p),.47,1.);
    vec3 x=(scene+haze)*v*.46;
    float band=smoothstep(.04,.40,dot(p,p));
    x+=power*vec3(.008,.44,.187)*(band*.84+.035)*(1.+.34*cos(time*4.));
    x=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);
    x=pow(x,vec3(.51));
    x+=.009*(noise(gl_FragCoord.xy+time)-.5);
    color=vec4(x,1.);
}
