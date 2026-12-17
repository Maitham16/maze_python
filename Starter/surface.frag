#version 330
in vec3 P;
in vec3 N;
in vec3 albedo;
in vec2 uv;
flat in int surface;
uniform vec3 eye;
uniform vec2 point;
uniform float glow;
uniform sampler2D blemish;
uniform sampler2D atlas;
uniform sampler2D reflection;
uniform vec2 viewport;
uniform bool mirror;
out vec4 fragColor;
const vec3 fog=vec3(.078,.158,.216);
float sq(float a){return a*a;}
float edge(float x,float cut){float w=max(fwidth(x)*.65,.0008);return smoothstep(cut-w,cut+w,x);}
float line(float x,float cut,float width){return 1.-edge(abs(x-cut),width);}
vec3 light(vec3 p,vec3 color,vec3 n,vec3 V,vec3 a,float shininess,float metal){
    vec3 L=p-P;
    float r=dot(L,L);
    L*=inversesqrt(r+.00001);
    float diffuse=max(0.,dot(n,L));
    float spec=pow(max(0.,dot(normalize(V+L),n)),shininess)*(shininess*.018+.225)*metal;
    return (a*diffuse+spec)*color/(.69+r);
}
void main(){
    bool aerial=abs(eye.y)>4.4;
    if(mirror && surface==1)discard;
    if((!aerial && surface>=6 && surface<=8) || (aerial && P.y>2.26)) discard;
    vec3 V=eye-P;
    float d=length(V);
    V/=d;
    vec3 n=normalize(N);
    if(dot(V,n)<-.001)discard;
    vec3 a=albedo;
    vec2 g=floor(P.xz/5.);
    vec2 f=P.xz-g*5.;
    vec2 loc=f-2.5;
    float fade=1.-exp(-.022*d-.00043*d*d);
    if(aerial) fade*=.117;
    float dist=length(P.xz-point*5.);
    float ring=glow*(.24*exp(-dist*dist*.29)+line(dist,.96,.066)*2.1+(1.-smoothstep(.0,.48,dist))*3.6);
    vec3 guide=vec3(3.6,1.58,.17);
    if(surface==6 || surface==7 || surface==8){
        vec2 st=(abs(n.y)>.75)?P.xz:(abs(n.x)>.7?P.zy:P.xy);
        vec3 tex=texture(blemish,st*.28).rgb;
        float grain=texture(blemish,st*3.).g;
        float bevel=max(abs(loc.x),abs(loc.y));
        vec3 mat=vec3(.039,.071,.091)*(.46+tex.r*.49+grain*.38);
        if(n.y>.5 && surface==6){
            mat*=1.24-.7*smoothstep(2.42,2.5,bevel);
            mat+=vec3(.035,.058,.068)*line(bevel,2.428,.024);
            mat*=1.-line(bevel,2.2,.032)*.75;
            float metal=length(abs(loc)-vec2(1.945));
            mat+=vec3(.07,.094,.1)*line(metal,.13,.042);
            mat*=1.-.91*(1.-edge(metal,.12));
            mat+=vec3(.02,.026,.03)*line(metal,.07,.03);
            mat*=.65+.35*smoothstep(0.,2.2,min(abs(loc.x),abs(loc.y)));
            mat+=guide*ring;
        }
        if(surface==8){
            vec2 sep=abs(P.xz-vec2(27.5,17.5))-vec2(27.8,17.8);
            float shadow=length(max(sep,vec2(0.)));
            mat*=.36+.36*tex.g;
            mat+=vec3(.022,.035,.04)*line(bevel,2.475,.018);
            mat*=.065+.935*smoothstep(0.,6.,shadow);
        }
        if(surface==7)mat+=vec3(.65,.24,.046)*line(P.y,-.241,.074);
        fragColor=vec4(mat,1.);
        return;
    }
    if(surface==3){
        fragColor=vec4(mix(a*1.6,fog,fade*.56),1.);
        return;
    }
    vec2 st=(abs(n.y)>.75)?P.xz:(abs(n.x)>.7?P.zy:P.xy);
    vec3 tex=texture(blemish,st*.28).rgb;
    float grain=texture(blemish,st*1.73).g;
    float blotch=texture(blemish,st*vec2(.185,.054)).r;
    float shine=28.;
    float metal=.24;
    float ao=1.;
    if(surface>=10) {
        float s=float(surface-10);
        vec2 u=(vec2(mod(s,2.),floor(s*.5))+uv)/vec2(2.,8.);
        float m=texture(atlas,u).a;
        if(m<.35)discard;
        if(surface==14){
            fragColor=vec4(mix(vec3(.4,5.1,2.1),fog,fade*.45),1.);return;
        }
        a=a*1.35;
    }
    if(surface==1){
        // Brushed deck plates, recessed drains, traction ribs and worn yellow paint.
        float border=max(abs(loc.x),abs(loc.y));
        vec2 tile=fract(st*1.2);
        vec2 k=abs(tile-.5);
        float seam=max(k.x,k.y);
        float b=.43+.53*tex.r+.25*blotch+.14*grain;
        a*=b;
        a*=1.-edge(seam,.492)*.87;
        a+=vec3(.23)*line(seam,.484,.0025);
        a*=1.-.86*line(length(k-vec2(.454)),0.,.013);
        float drains=max(line(abs(loc.x),1.83,.16)*float(abs(loc.y)<1.9),
                         line(abs(loc.y),1.83,.16)*float(abs(loc.x)<1.9));
        float grille=abs(fract((abs(loc.x)>abs(loc.y)?P.z:P.x)*14.)-.5);
        a*=mix(1.,.092+.53*edge(grille,.25),drains);
        float stripe=max(line(abs(loc.x),1.54,.034)*float(abs(loc.y)<1.55),
                         line(abs(loc.y),1.54,.034)*float(abs(loc.x)<1.55));
        float dash=max(line(abs(loc.x),1.24,.032)*float(abs(loc.y)<.96),
                       line(abs(loc.y),1.24,.032)*float(abs(loc.x)<.96));
        dash*=edge(fract((abs(loc.x)>abs(loc.y)?P.z:P.x)*1.6),.5);
        float paint=max(stripe,dash)*smoothstep(.20,.52,grain*.44+tex.b*.56);
        a=mix(a,vec3(.85,.45,.05),paint);
        ao=.69+.31*(1.-smoothstep(1.65,2.55,border));
        float wet=smoothstep(.22,.62,tex.b*.51+tex.r*.49);
        float roughness=.11+.49*(1.-wet)+.22*drains+.17*paint;
        n=normalize(n+vec3(tex.g-.5,0.,grain-.5)*roughness*.135);
        vec2 u=gl_FragCoord.xy/viewport;
        vec2 shift=(tex.gb-.5)*vec2(.006,.026)*roughness;
        vec3 refl=textureLod(reflection,vec2(u.x,1.-u.y)+shift,1.45+roughness*4.8).rgb;
        float fres=.056+.86*pow(1.-abs(V.y),3.7);
        float mask=clamp(1.-drains*.89-paint*.48-edge(seam,.492),0.,1.);
        fragColor=vec4(refl*(fres+.065)*mask*(.4+.74*wet),1.);
        shine=87.;metal=.12;
    }else{
        fragColor=vec4(0.,0.,0.,1.);
        if(surface<10){
            float wear=(.59+.42*tex.r+.29*grain+.21*blotch);
            a*=wear;
            if(surface==4 || surface==5) {
                a*=.73+.4*blotch;
                float crack=smoothstep(.67,.87,tex.b*.53+grain*.47);
                a=mix(a,vec3(.112,.08,.065),crack*.62);
                float bevel=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
                a*=.51+.49*smoothstep(.0,.012,bevel);
                a+=.12*line(bevel,.008,.0018);
                if(surface==4){
                    a*=1.-.5*line(length(vec2(abs(uv.x-.5),abs(uv.y-.5))*vec2(.99,3.44)-vec2(.409,1.16)),0.,.027);
                }
            }
            if(surface==2){metal=.68;shine=63.;}
            n=normalize(n+(tex.rgb-.5)*.053+(grain-.5)*.027);
        }
        ao=(.35+.65*smoothstep(.0,.78,P.y))*(1.-.48*smoothstep(3.21,4.0,P.y));
    }
    vec3 col=a*(vec3(.044,.094,.156)+vec3(.048,.073,.088)*max(n.y,0.));
    vec3 center=vec3(g.x*5.+2.5,3.485,g.y*5.+2.5);
    float temp=mod(g.x+g.y,3.);
    vec3 mainCol=temp==0.?vec3(2.4,3.4,4.25):vec3(4.4,5.4,5.7);
    col+=light(center,mainCol,n,V,a,shine,metal);
    vec3 side=abs(loc.x)>abs(loc.y)?vec3(sign(loc.x),0,0):vec3(0,0,sign(loc.y));
    vec3 ortho=vec3(side.z,0,-side.x);
    vec3 base=center-vec3(0,1.82,0)+side*1.82;
    vec3 accent=mod(g.x,2.)==0.?vec3(.055,.87,1.82):vec3(3.65,.91,.12);
    col+=light(base+ortho*1.89,accent*.79,n,V,a,shine,metal);
    col+=light(base-ortho*1.89,accent*.79,n,V,a,shine,metal);
    col+=light(center+side*2.-vec3(0,3.16,0),vec3(.09,.79,1.48),n,V,a,shine,.19);
    if(surface>=10)col+=a*.34;
    if(surface!=1 && surface!=3){
        float beam=1.-.53*exp(-6.*min(abs(abs(loc.x)-2.5),abs(abs(loc.y)-2.5)));
        float vertical=1.-.56*exp(-6.*abs(3.36-P.y));
        col*=beam*vertical;
    }
    col*=ao;
    col+=fragColor.rgb;
    if(aerial && surface==1){
        col=col*.79+vec3(.013,.072,.096);
        if(g==vec2(5.,3.))col+=vec3(.014,.63,.24)*exp(-dot(loc,loc)*.34);
        col+=guide*ring;
        col+=guide*.17*exp(-dist*dist*.113)*glow;
    }
    col=mix(col,fog,fade);
    fragColor=vec4(col,1.);
}
