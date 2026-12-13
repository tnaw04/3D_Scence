#version 330
uniform sampler2D frame, zbuf, grain, credit;
uniform float time,hot,zone,flash,storm,black;
in vec2 uv;
out vec4 frag;
void main(){
    vec2 p=uv;
    if(p.y<.099 || p.y>.901 || black>.999){
        frag=vec4(0,0,0,1);
        return;
    }
    vec4 a=textureLod(frame,p,0.);
    float z=texture(zbuf,p).r;
    vec3 rgb=a.rgb;
    if(z>.999998){
        vec3 sky=mix(vec3(.014,.038,.095),vec3(.08,.185,.29),1.-p.y);
        sky=mix(sky,mix(vec3(.115,.026,.026),vec3(.61,.12,.055),pow(1.-p.y,3.)),hot);
        if(zone>4.5)sky=mix(vec3(.74,.88,1.),vec3(.205,.59,.87),p.y);
        rgb=sky;
    }
    vec4 b=textureLod(frame,p,3.6);
    vec4 c=textureLod(frame,p,5.8);
    vec4 d=textureLod(frame,p,7.4);
    vec3 glow=b.rgb*sqrt(b.a)*.39+c.rgb*sqrt(c.a)*.57+d.rgb*sqrt(d.a)*.66;
    glow*=1.24;
    float depthJump=abs(textureOffset(zbuf,p,ivec2(-1,0)).r-z)+abs(textureOffset(zbuf,p,ivec2(0,1)).r-z);
    float edge=smoothstep(.014,.085,depthJump/max(.000015,1.-z));
    rgb*=1.-.6*edge*(1.-a.a);
    if(time>12.8)glow*=.57;
    rgb+=glow;
    if(time>=140.8833 && time<146.0166){
        vec2 center=vec2(.50,.57+.36*smoothstep(142.,146.,time));
        vec2 v=(p-center)*vec2(1.777,1.);
        float radius=length(v);
        float wave=textureLod(grain,v*vec2(.16,.10),0.).r;
        float rim=sin(radius*61.+wave*2.);
        rgb+=vec3(.42,.69,1.)*(.37*exp(-radius*7.)+.93*exp(-radius*radius*710.)+.24*pow(max(0.,rim),3.)*max(0.,1.-radius*1.61));
    }
    if(time>12.8)rgb=rgb/(1.+.46*max(rgb-.76,vec3(0.)));

    if(storm>.01){
        vec2 q=p*vec2(56.,29.)+vec2(.84*time,-time*2.1);
        vec3 h=textureLod(grain,(floor(q)+.5)/256.,0.).rgb;
        float r=length((fract(q)-.5)*vec2(1.5,1.));
        float ember=smoothstep(.84,1.,h.r)*max(0.,1.-r*7.3);
        rgb+=vec3(1.7,.58,.09)*ember*storm;
    }
    float w=length((p-.5)*vec2(1.04,1.28));
    rgb*=1.038-.49*smoothstep(.26,.785,w);
    rgb+=vec3(.01,.003,.009);
    rgb+=.016*(textureLod(grain,uv*vec2(8.,4.)+fract(time*14.),0.).x-.5);
    rgb=mix(rgb,vec3(1.),flash);
    if(zone>4.5){
        float motes=textureLod(grain,p*vec2(1.22,.69)+time*vec2(.021,.009),0.).r;
        rgb+=vec3(.09,.09,.062)*smoothstep(.9,1.,motes);
        rgb+=vec3(.19,.18,.123)*smoothstep(.55,.99,p.y)*(1.-p.x);
    }
    if(time>=317.45){
        vec2 card=(vec2(p.x,1.-p.y)-.5)/vec2(.264,.11)+.5;
        if(all(greaterThan(card,vec2(0))) && all(lessThan(card,vec2(1)))){
            float ink=texture(credit,card).r;
            rgb=mix(rgb,vec3(.99,.985,.94),ink*.84*smoothstep(317.45,319.35,time));
        }
    }
    frag=vec4(rgb*(1.-black),1.);
}
