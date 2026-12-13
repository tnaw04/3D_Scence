#version 330
in vec3 point, normal;
in vec4 albedo;
in float joint;
uniform mat4 bones[128];
uniform mat4 vp;
uniform float time;
out vec3 ws, norm, base;
out vec3 local;
flat out int kind;
void main(){
    mat4 matrix=bones[int(joint+.5)];
    kind=int(albedo.w+.5);
    base=albedo.rgb;
    local=point;
    vec3 p=point;
    if(kind==9){
        float f=pow(clamp((.225-p.z)/.34,0.,1.),2.)*(.46+.26*sin(time*3.90)+.16*sin(time*7.8));
        p+=vec3(.012*sin(p.y*17.+p.z*19.),.023+.014*sin(p.x*22.+p.z*9.),.007+.006*cos(p.x*15.))*f;
    }
    if(kind==4 && p.z>0.) {
        p.xy+=p.z*.10*vec2(sin(p.z*6.-time*9.+p.x*3.),cos(p.z*4.-time*10.+p.y*5.));
        p.z*=1.+.12*sin(p.x*5.+time*12.);
    }
    if(kind==4 && time>=281.46 && time<284.34 && length(point)>.73){
        p=normalize(p)*(.91+.09*sin(point.z*9.-time*17.));
    }
    ws=(matrix*vec4(p,1.)).xyz;
    norm=normalize(mat3(matrix)*normal);
    gl_Position=vp*vec4(ws,1.);
}
