#version 330
in vec3 ws,norm,base,local;
flat in int kind;
out vec4 frag;
uniform vec3 eye;
uniform float time,hot,zone;
uniform vec4 fires[3];
uniform sampler2D grain;
float noise(vec2 p){return texture(grain,p/256.).r;}
float fbm(vec2 p){return .54*noise(p)+.30*noise(p*2.43)+.16*noise(p*6.1);}
void main(){
    vec3 V=eye-ws;
    float dist=length(V);
    V/=max(.00001,dist);
    vec3 N=norm*sign(dot(V,norm));
    bool forest=zone>4.5;
    bool hall=zone<.5;
    bool lava=zone>3.5 && zone<4.5;
    vec3 lit=vec3(0.);
    float bloom=0.;
    float radiance=0.;
    for(int k=0;k<3;++k){
        vec3 ray=fires[k].xyz-ws;
        float fall=fires[k].w/max(.03,length(ray));
        radiance+=clamp(fall*fall*2.3,0.,1.6)*(.37+.63*max(dot(N,normalize(ray)),0.));
    }
    vec3 ember=vec3(1.,.305,.046)*radiance;
    vec3 haze=forest?vec3(.53,.69,.77):mix(vec3(.037,.08,.133),vec3(.41,.071,.028),hot);
    if(kind==1 || kind==2 || kind==5){
        lit=base*(kind==2?.74:1.14);
        if (kind==2 && !forest) lit=mix(lit,vec3(.86,.19,.046)*base.g,hot*.73);
        bloom=kind==2?.38:.91;
    }else if(kind==3){
        vec2 p=ws.xy;
        float n=fbm(p*.51+vec2(.04*time,0.));
        float cracks=sin(n*22.+fbm(p*3.-.17*time)*4.4);
        float col=clamp(1.8*n-.56+.21*cracks,.0,1.);
        lit=mix(vec3(.184,.009,.038),vec3(.93,.044,.003),smoothstep(.07,.6,col));
        lit=mix(lit,vec3(1.,.81,.045),smoothstep(.59,.99,col));
        bloom=col;
    }else if(kind==4){
        float field=fbm(local.xy*2.1+vec2(local.z*2.7,time*1.6-local.z*3.5));
        float fuel=.12+.55*base.g+.43*field-.22*local.z+.07*sin(time*13.+local.x*5.);
        lit=mix(vec3(.89,.04,.003),vec3(1.,.43,.008),smoothstep(.25,.53,fuel));
        lit=mix(lit,vec3(1.,.97,.38),smoothstep(.55,.81,fuel));
        lit+=vec3(0.,.13,.55)*smoothstep(.92,1.03,fuel);
        bloom=.79;
    }else if(kind>6){
        float f=dot(N,normalize(vec3(-.46,-.58,.61)));
        float g=dot(N,normalize(vec3(.32,-.3,-.74)));
        float facing=abs(dot(N,V));
        float edge=1.-smoothstep(.055,.37,facing);
        vec3 cold=hall?vec3(.65,.79,.72):vec3(.57,.69,.84);
        vec3 key=mix(cold,vec3(.96,.45,.255),hot);
        float value=mix(.46+.48*smoothstep(.18,.25,f),.52+.46*smoothstep(.045,.15,g),hot);
        lit=base*(key*value+.075+ember*.81);
        lit+=edge*mix(vec3(.095,.18,.26),vec3(.47,.115,.03),hot)*(.35+max(N.z,0.));
        if(kind==8){
            lit=base*(.82+.26*key+.48*ember);
            if(base.r>.52 && base.g<.23){lit.r=1.;bloom=.28;}
        }
        if(zone==2.)lit+=max(0.,N.z)*vec3(.08,.12,.15);
    }else{
        float key=.54+.36*max(dot(N,normalize(vec3(-.41,-.27,.87))),0.);
        lit=base*key;
        if(kind==6)lit=base*(.35+.38*N.z);
        if(!forest){
            lit*=mix(vec3(.66,.87,1.06),vec3(.92,.29,.33),hot);
            lit+=ember*(.12+base*.78);
            if(hall){
                float strip=abs(mod(ws.x+.98,2.6)-1.3);
                lit+=vec3(.034,.23,.195)*exp(-strip*5.)*clamp(.82-abs(ws.z-1.6)*.46,.0,1.);
                lit+=vec3(.075,.095,.003)*smoothstep(2.3,3.,ws.z);
            }
            if(lava){
                float value=fbm(ws.xy*.83+vec2(0.,time*.036));
                float v=smoothstep(.555,.84,value)*clamp(1.-ws.z*2.,.0,1.);
                lit+=vec3(.65,.055,.011)*v;
                bloom+=v*.53;
                if(ws.z<.36)lit+=vec3(.075,.015,.004)*(1.-abs(N.z));
            }
        }else{
            vec2 surf=abs(N.z)>.62?ws.xy:(abs(N.x)>.66?ws.yz:ws.xz);
            float cloud=fbm(surf*.91);
            float dots=fbm(surf*13.);
            vec3 surface=base;
            if(base.r>.54 && base.g>.62 && ws.z>1.6){
                float leaves=fbm(surf*5.3);
                float flower=smoothstep(.45,.63,dots)*smoothstep(.35,.59,leaves);
                surface=mix(base*vec3(.83,.86,.63),vec3(1.,.98,.837),flower);
            }else if(base.r>.15 && base.r<.35 && base.r>base.g){
                surface*=.59+.62*noise(vec2((ws.x+ws.y)*38.,ws.z*1.6));
            }
            float key=dot(normalize(vec3(.43,-.22,.86)),N);
            float flecks=smoothstep(.48,.75,dots*.52+cloud*.48);
            float leafShadow=smoothstep(.27,.51,cloud);
            lit=surface*(.50+.41*leafShadow+.12*key+.32*flecks);
            lit+=vec3(.085,.11,.09)*smoothstep(2.,28.,dist);
        }
    }
    if(time>278.57 && time<284.34){
        if(kind==0){lit*=vec3(.49,.29,.35);bloom*=.25;}
        if(kind==7 && N.z>.18)lit*=vec3(.73,.59,.55);
        if(kind==4 && time>=281.46){
            float waves=sin((local.x+local.y+local.z)*7.5+time*12.+noise(local.yz*5.)*3.);
            lit=mix(vec3(.98,.20,.012),vec3(1.,.95,.33),smoothstep(-.68,.58,waves));
        }
    }
    float fog=smoothstep(2.,forest?90.:77.,dist)*(forest?.62:.69);
    if(kind==4 || kind==1)fog*=.17;
    frag=vec4(mix(lit,haze,fog),bloom);
}
