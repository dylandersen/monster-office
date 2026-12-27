// Atmospheric layers use camera position for parallax. Water, stars and
// reflections only run on pixels outside the cached hull of the room.
uniform highp sampler2D coast;
uniform vec4 lookout;   // camera x, y, aspect, campus view
uniform float storm;

vec4 strip(float layer, vec2 pos) {
    vec2 st=vec2(pos.x,.25*(layer+clamp(pos.y,.009,.991)));
    return texture(coast,st);
}

vec3 silhouette(vec3 behind,vec4 layer,vec3 dark,float strength) {
    vec3 duskShade=dark*layer.a+layer.rgb*vec3(.21,.19,.25);
    float lamp=smoothstep(.57,.82,layer.r-layer.b);
    duskShade+=vec3(.73,.51,.21)*lamp;
    vec3 front=mix(layer.rgb,duskShade,night);
    return behind*(1.-layer.a*strength)+front*strength;
}

vec3 harborSky(vec2 p) {
    float t=sky.y;
    float a=lookout.z;
    float wide=max(1.,a);
    float hq=lookout.w;
    float scene=1.-.64*(1.-hq);
    float x=(p.x-.5)*a;
    float h=lookout.y;
    float key=lookout.x;
    float water=mix(.182,.47,hq)+clamp((18.-h)*.0027,-.09,.065);
    float shade=smoothstep(0.,1.,p.y-water);
    float tide=p.y-water;
    float dawn=sin(night*3.1416);
    vec3 seafoam=vec3(.64,.868,.855);
    if(sky.x==0. || sky.x==5.)seafoam=vec3(.996,.808,.636);
    if(sky.x==6. || sky.x==2.)seafoam=vec3(.57,.815,.91);
    if(sky.x==3.)seafoam=vec3(.68,.86,.711);
    vec3 morning=mix(vec3(1.,.944,.788),seafoam,smoothstep(-.11,.56,tide));
    morning=mix(morning,vec3(.98,.70,.574),dawn*.73*(1.-smoothstep(.09,.66,tide)));
    vec3 midnight=mix(vec3(.33,.374,.547),vec3(.08,.14,.27),smoothstep(-.18,.57,tide));
    vec3 color=mix(morning,midnight,night);
    vec2 tile=p*vec2(31.*a,31.);
    float rnd=hash(floor(tile));
    vec2 dist=fract(tile)-.16-.68*vec2(rnd,hash(floor(tile)+9.));
    float star=step(.74,rnd)*(1.-smoothstep(.007,.068,length(dist)))*(.61+.35*sin(1.7*t+139.*rnd));
    color+=star*vec3(1.,.93,.68)*night;
    float sunX=.183*a-key*.00064;
    float sunY=mix(.68,.766,hq)+.091*night;
    vec2 center=vec2(x-sunX,p.y-sunY);
    float rad=mix(.079,.058,night)*min(1.,a+.15);
    float radius=length(center);
    vec3 disc=mix(vec3(1.,.798,.368),vec3(1.,.923,.683),night);
    float mask=1.-smoothstep(rad-.001,rad+.001,radius);
    color+=vec3(.089,.062,.022)*exp(-8.*radius);
    color=mix(color,disc,.154*(1.-smoothstep(rad+.025,rad+.028,radius)));
    color=mix(color,disc,mask);
    if(night>.44){
        float crescent=length(center-vec2(-.027,.023));
        color=mix(color,midnight,(1.-smoothstep(rad*.94,rad*.976,crescent))*mask*smoothstep(.49,.93,night));
    }
    if(tide>0.){
        vec4 high=strip(0.,vec2(.39+x*.491+key*.00107+t*.0022,(.97-p.y)*2.92));
        vec4 low=strip(0.,vec2(.05+x*.663+key*.00178-t*.0029,(.815-p.y)*3.14));
        color=silhouette(color,high,vec3(.27,.34,.451),.97);
        color=silhouette(color,low,vec3(.27,.32,.44),.80);
        float span=clamp(a*.252,.17,.304);
        vec4 far=strip(1.,vec2(.159+x*.456+key*.0022,1.-tide/span));
        color=silhouette(color,far,vec3(.17,.224,.331),.94);
        vec4 home=strip(2.,vec2(.476+x*.537+key*.0036,1.-tide/(span*.76)));
        color=silhouette(color,home,vec3(.06,.146,.22),.89);
    }else{
        float seaDepth=clamp(-tide/max(water,.001),0.,1.);
        vec3 daySea=mix(vec3(.462,.802,.749),vec3(.214,.608,.659),seaDepth);
        vec3 lateSea=mix(vec3(.138,.36,.425),vec3(.063,.198,.322),seaDepth);
        color=mix(daySea,lateSea,night);
        vec2 waterUv=vec2(.374+x*.67+key*.0052+.0038*t,seaDepth*1.52);
        vec4 ripples=strip(3.,vec2(waterUv.x,fract(waterUv.y)));
        float glint=exp(-abs(x-sunX)*17./(.3+seaDepth*1.17));
        float shimmer=.5+.5*cos(seaDepth*164.+sin(t*1.6+seaDepth*29.)*1.97);
        color+=disc*(.076+.187*shimmer)*glint;
        float boat=smoothstep(.35,1.,abs(ripples.g-ripples.r)+abs(ripples.b-ripples.r));
        color=silhouette(color,ripples,vec3(.13,.232,.294),.383+boat*.38);
        color+=vec3(.068,.066,.046)*smoothstep(-.009,.002,tide);
    }
    vec3 fog=mix(vec3(.914,.93,.824),vec3(.19,.231,.326),night);
    color=mix(fog,color,scene);
    if(storm>0.)color=mix(color,vec3(dot(color,vec3(.21,.72,.07)))*vec3(.82,.914,1.),.41);
    return color;
}
