#version 330
uniform sampler2D rgb;
out vec4 samples;
void main(){
    int y=int(gl_FragCoord.y);
    int x=int(gl_FragCoord.x)*4;
    int h=textureSize(rgb,0).y;
    if(y<h){
        vec3 luma=vec3(.2126,.7152,.0722);
        samples=(16.+219.*vec4(dot(texelFetch(rgb,ivec2(x,y),0).rgb,luma),dot(texelFetch(rgb,ivec2(x+1,y),0).rgb,luma),dot(texelFetch(rgb,ivec2(x+2,y),0).rgb,luma),dot(texelFetch(rgb,ivec2(x+3,y),0).rgb,luma)))/255.;
    }else{
        vec2 size=vec2(textureSize(rgb,0));
        vec2 p=vec2(float(x)+1.,float(2*(y-h))+1.);
        vec3 a=texture(rgb,p/size).rgb;
        vec3 b=texture(rgb,(p+vec2(2.,0.))/size).rgb;
        vec3 cb=vec3(-.114572,-.385428,.50),cr=vec3(.50,-.454153,-.045847);
        samples=(128.+224.*vec4(dot(a,cb),dot(a,cr),dot(b,cb),dot(b,cr)))/255.;
    }
}
