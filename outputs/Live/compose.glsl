#version 330
in vec2 uv;
layout(location=0) out vec4 frag;
layout(location=1) out vec4 clean;
uniform sampler2D beforeTex,nowTex,historyTex,groups;
uniform float phase,contrast,intensity,spatial,chase,scatter,dt,groupGain;
uniform int transition,pattern;
uniform vec2 safe,zoom,flip;
uniform vec3 first,second;
uniform float turn;
uniform vec2 size;
uniform bool blackout,freeze,raw,interrupted;
uniform float ceiling;
uniform bool heroA,heroB;
uniform vec3 gate,gateColor;
vec3 paint(sampler2D pic,vec2 p,bool hero){
 if(hero){
  vec3 c=textureLod(pic,p,0.).rgb;
  vec3 bloom=textureLod(pic,p,3.).rgb*.16+textureLod(pic,p,5.).rgb*.16;
  vec4 group=texture(groups,vec2(p.x,.5));
  vec3 inked=mix(c,c*(.44+group.rgb*1.12),spatial*.62);
  return pow(max(vec3(0.),inked+max(vec3(0.),bloom-.029)),vec3(contrast))*(1.+.55*chase*(group.a-.42));
 }
 vec2 v=textureLod(pic,p,0.).rg;
 float h=clamp(v.g,0.,1.);
 vec3 ink=mix(first,second,h);
 vec4 g=texture(groups,vec2(p.x,.5));
 ink=mix(ink,g.rgb,spatial);
 float grain=fract(52.982*fract(dot(floor(p*vec2(47.,26.)),vec2(.06711,.005837))));
 float lum=v.r*(1.+chase*(g.a-.42)+scatter*(grain-.5)*.8)*mix(1.,.52+g.a*.87,groupGain);
 return ink*(1.-exp(-1.85*pow(max(lum,0.),contrast)))+.094*ink*max(0.,lum-.64);
}
vec3 mixOut(vec2 p){
 float t=smoothstep(0.,1.,phase);
 if(t>=1.||transition==7)return paint(nowTex,p,heroB);
 vec2 d=p-.5;
 float w=t*(1.-t);
 if(transition==4)return mix(paint(beforeTex,.5+d*(1.-t*.36),heroA),paint(nowTex,.5+d*(1.38-.38*t),heroB),t);
 if(transition==8)p+=w*.18*sin(p.yx*12.+t*4.);
 vec3 a=paint(beforeTex,p,heroA),b=paint(nowTex,p,heroB);
 if(transition==1)return a*(1.-smoothstep(0.,.5,t))+b*smoothstep(.5,1.,t);
 if(transition==2)t=smoothstep(p.x-.09,p.x+.09,t*1.2-.1);
 if(transition==3)t=smoothstep(length(d)-.05,length(d)+.05,t*.82-.06);
 if(transition==5){
  float n=fract(52.982*fract(dot(floor(p*size/8.),vec2(.06711,.005837))));
  t=smoothstep(n-.12,n+.12,t*1.26-.13);
 }
 if(transition==6){
  for(int j=0;j<12;j++){
   vec2 q=p+w*.085*vec2(cos(float(j)*2.4),sin(float(j)*2.4))*sqrt((float(j)+1.)/12.);
   a+=paint(beforeTex,q,heroA);b+=paint(nowTex,q,heroB);
  }a/=13.;b/=13.;
 }
 if(transition==9)t=smoothstep(.04,.96,t+dot(b-a,vec3(.2,.6,.2))*w*1.64);
 return mix(a,b,t);
}
void main(){
 if(blackout){clean=frag=vec4(0.,0.,0.,1.);return;}
 vec3 prev=texture(historyTex,uv).rgb;
 if(freeze&&!raw){clean=frag=vec4(min(prev,vec3(intensity)),1.);return;}
 vec2 q=(uv-.5)*flip;
 vec2 p=mat2(cos(turn),sin(turn),-sin(turn),cos(turn))*q*zoom+.5;
 float opacity=0.;
 vec3 col=vec3(0.);
 if(all(lessThanEqual(abs(q),.5-safe))&&all(lessThanEqual(abs(p-.5),vec2(.5)))){
  if(pattern==1){
   vec2 x=mod(floor(uv*size),64.);
   col=vec3(.04,.08,.105)+vec3(.31)*float(min(x.x,x.y)<1.);
   if(min(abs(q.x*size.x),abs(q.y*size.y))<1.)col=vec3(.87,.41,.13);
   if(min((.5-safe.x-abs(q.x))*size.x,(.5-safe.y-abs(q.y))*size.y)<2.)col=vec3(.4,.91,.72);
  }else if(pattern==2)col=vec3(floor(p.x*11.)/13.);
  else if(pattern==3)col=vec3(p.x<.333?1.:0.,p.x>=.333&&p.x<.667?1.:0.,p.x>=.667?1.:0.)*.65;
  else {
   col=interrupted?paint(nowTex,p,heroB):mixOut(p);
   if(!raw && gate.x<.5 && any(greaterThan(gateColor,vec3(0.))))opacity=gate.y;
  }
 }
 // Smooth scenery only. A flash never enters the next frame's history.
 col=clamp(col,0.,1.)*intensity;
 // A re-take starts in output space. The saved frame already has the crop and color transform.
 if(interrupted)col=mix(texture(beforeTex,uv).rgb,col,smoothstep(0.,1.,phase));
 if(!raw)col=min(vec3(ceiling),prev+clamp(col-prev,-vec3(dt*3.85),vec3(dt*3.6)));
 clean=vec4(col,1.);
 frag=vec4(mix(col,gateColor*intensity,opacity),1.);
}
