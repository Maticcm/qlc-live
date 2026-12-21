// Coordinates are in camera space with positive depth. Palette is evaluated per material.
uniform float t,ar,zoom,roll,pixel,beat,high,detail,drive,energy,build,release,impact,rest,openGate,breath,turn,bar,hit,ink,travel,cam;
uniform vec3 A,B;
uniform vec2 offset;
uniform vec4 lights,aim,columns;
uniform int scene;
uniform sampler2D title;
uniform int word;
const float PI=3.14159265, TAU=6.28318531;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float rnd(uint n){n=((n>>16u)^n)*0x7feb352du;n=((n>>15u)^n)*0x846ca68bu;return float((n>>16u)^n)/4294967296.;}
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
float halo(float d,float w){return w*w/(w*w+d*d);}
vec3 tint(float x){return mix(A,B,sat(x));}
vec3 ice(vec3 color){return mix(color,vec3(1.),.54);}
vec3 film(vec3 x){x=max(x,0.);return pow(x/(x+.67),vec3(.82));}
vec4 project(vec3 p){
 float z=max(.002,p.z);
 vec2 q=rot(roll)*(1.78*p.xy*zoom)+offset*z;
 return vec4(q.x/ar,q.y,z*1.001-.16,z);
}
float noise(vec2 p){
 vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
 uint j=uint(int(a.x)+int(a.y)*7151);
 return mix(mix(rnd(j),rnd(j+1u),b.x),mix(rnd(j+7151u),rnd(j+7152u),b.x),b.y);
}
float mist(vec2 q){
 float m=0.;mat2 t0=mat2(1.6,-1.3,1.3,1.6);
 for(int j=0;j<4;j++){m+=noise(q)*(.54/float(1<<j));q=t0*q+2.6;}
 return m;
}
vec3 studio(vec3 v){
 // Long raised softboxes, a narrow rim strip and a black horizon.
 vec3 r=v;r.xy=rot(.36+.2*sin(t*.4))*r.xy;
 float f=atan(r.x,r.z);
 float sky=smoothstep(.03,.81,r.y);

 vec3 col=.012*tint(.5)+.28*sky*tint(.6+.42*sin(f));
 col+=vec3(.74,.82,1.)*pow(max(r.y,0.),18.)*2.;
 col+=ice(A)*halo(r.y-.42-.16*cos(f*2.),.031)*(1.2+1.1*cos(f*2.7));
 col+=A*halo(r.y+.24+.19*sin(f),.054)*1.8;
 col+=B*halo(r.x+.46,.12)*1.5*smoothstep(-.8,.4,r.y);
 col+=ice(B)*halo(r.x-.2,.018)*smoothstep(.2,.82,-r.y)*3.;
 col+=vec3(1.65)*halo(r.y+.84,.025);
 return col;
}
#ifdef SKY
in vec2 uv;
out vec4 frag;
float arc(float x,float y){return abs(x-y);}
vec3 world(vec2 p){
 float r=length(p),a=atan(p.y,p.x),ts=t*.28;
 float n=mist(p*2.2+vec2(ts*.17,-ts*.11));
 float haze=(.13+.87*n)*exp(-r*1.57);
 vec3 col=tint(.5+.43*p.x)*haze*.078;
 if(scene==23||scene==28){
  float j=scene==28?.16:-.12;
  col+=ice(A)*(.36+.54*openGate)*exp(-4.7*length(p-vec2(0.,j)))*(.44+.78*n);
  col+=B*.17*exp(-abs(p.y+.35)*4.);
  if(scene==28){
   float rr=length(p-vec2(0.,.26));
   col+=ice(B)*(.23*halo(rr-.186,.014)+1.2*halo(rr-.186,.002));
   col+=A*.24*halo(rr-.23,.0016);
   float petals=.5+.5*cos(16.*atan(p.y-.26,p.x)+t*.12);
   col+=A*.48*halo(rr-.154-.013*petals,.0025);
  }else{
   col+=ice(A)*halo(p.x,.002)*.67*(1.-smoothstep(.08,.32,abs(p.y-j)));
  }
 }else if(scene==24){
  vec2 q=rot(.35*sin(ts))*p;q.y*=4.7;
  float h=.24+.055*breath-.14*build+.12*release;
  col+=tint(.46+p.x)*(.22+.6*build)*exp(-abs(length(q)-h)*10.);
  col+=ice(A)*halo(length(q)-h,.007)*.62;
  col+=A*(.24+.38*build)*exp(-abs(r-h)*13.);
  if(r<h*.83)col*=.035;
  col+=ice(B)*halo(r-h*.83,.0032)*.9;
  float ring=length(q*vec2(.73,.56));
  col+=A*(.31+.4*drive)*halo(ring-h,.014);
  col+=tint(.5+.43*sin(a+t))*(.45+.7*release)*halo(r-h-.058-.41*release,.007);
  col+=ice(B)*halo(r-h-1.6*pow(1.-impact,.72),.021)*impact*.79;
 }else if(scene==25||scene==27){
  vec2 q=p;q.y+=.87;
  col+=.088*B*exp(-r*r*1.6)+.14*A*exp(-sq(q.y*13.)-sq(q.x*1.55));
  col+=ice(B)*.051*halo(q.y,.003)*exp(-abs(p.x)*2.1);
  if(scene==27)col+=.22*tint(.5+p.x)*exp(-sq((r-.7)*3.1))*(.2+.65*n);
 }else if(scene==26){
  vec2 q=rot(.37+.14*sin(t*.16))*p;
  vec2 stretch=vec2(q.x*.74,q.y*2.6)+vec2(.02*t,0.);
  float gas=mist(stretch*2.+n*1.9);
  float veil=exp(-abs(q.y-.24*(gas-.54))*3.6);
  col+=tint(.5+.7*q.x)*pow(gas,3.)*veil*1.5;
  col+=ice(B)*halo(q.y-.23*(gas-.48),.17)*pow(n,4.)*1.2;
  vec2 center=vec2(-.43+.28*cos(.23*t),.15+.09*sin(.17*t));
  float d=length(p-center)-.32-.09*build-.19*release;
  float limb=sat(dot(normalize(p-center),normalize(vec2(.8,.3))));
  if(d<0.)col=vec3(.001)+A*.07*limb*limb*n;
  col+=ice(A)*limb*limb*(.5*exp(-abs(d)*19.)+1.6*halo(d,.004));
  col+=B*.14*halo(d,.016);
  vec2 satPos=center+vec2(.61*cos(ts*.66),.29*sin(ts*.66)-.26);
  float small=length(p-satPos)-.073;
  float crescent=sat(dot(normalize(p-satPos),normalize(center-satPos)));
  if(small<0.)col=vec3(.003)+B*.045*crescent;
  col+=ice(B)*halo(small,.0034)*crescent;
 }else if(scene==29){
  col+=tint(.5+p.x*.4)*(.16+.4*impact)*exp(-abs(p.y)*3.)*(n+.2);
  col+=ice(A)*halo(p.y,.003)*.6*exp(-abs(p.x));
 }else if(scene==30||scene==32){
  bool sun=scene==32;
  float gate=sun?2.8:.44+.105*breath+.29*build+1.82*release+.16*impact;
  float w=r-gate;
  vec2 q=p;
  q/=sun?1.:min(1.34,max(.68,gate*.82));
  if(!sun)q*=.85;
  q.y-=.03;
  float level=sun?-.16:-.08;
  float sky=q.y-level;
  vec3 horizon=sun?mix(vec3(1.,.25,.04),A,.22):ice(A);
  vec3 top=sun?mix(vec3(.18,.032,.31),B,.52):B;
  float sunR=sun?.245+.04*breath+.08*release:.18+.05*breath;
  vec2 disk=vec2(q.x,q.y-(sun?.135-.17*build+.21*release+.035*sin(ts):.12));
  float d=length(disk)-sunR;
  vec3 skyCol=horizon*.85*exp(-abs(sky)*3.6)+top*(.43+.4*n)*exp(-abs(sky)*.92);
  skyCol*=.56+.42*n;
  skyCol+=horizon*(.27*exp(-abs(d)*5.)+.08*exp(-abs(q.x)));
  vec3 sunColor=mix(horizon,vec3(1.,.87,.69),sat(disk.y+.42));
  skyCol+=sunColor*(.74+.34*openGate)*(1.-smoothstep(-pixel,pixel,d));
  for(int j=0;j<4;j++){
   float J=float(j);
   float hill=mist(vec2(q.x*(2.+.55*J)+t*(.018+.016*J),3.14*J+1.))*mix(.56,.24,sat(J*.2));
   float ridge=level+.62*hill-.044*J-.07+.055*abs(q.x);
   skyCol=mix(skyCol,top*(.072+.21*(1.-J/3.))*hill+.19*horizon*exp(-abs(q.x)*2.-J*.77),1.-smoothstep(0.,.004,q.y-ridge));
  }
  if(sky<0.){
   float l=-sky,ref=(q.x/(.13+l*.9));
   float rip=noise(vec2(q.x*29./(l+.16),6./(l+.09)+t*1.5));
   skyCol=.11*top*exp(-l)+horizon*exp(-l*2.4)*(.03+.86*exp(-sq(ref+(.5-rip)*1.1))*pow(rip,2.1));
   skyCol+=ice(horizon)*.18*exp(-11.*l)*rip;
  }
  if(sun)col=skyCol+vec3(.86,.34,.12)*halo(q.y-level-.08,.043)*exp(-abs(q.x)*2.1)*(.33+.5*build);
  else{
   col=mix(skyCol,col,smoothstep(-.016,0.,w));
   col+=tint(.5+.5*cos(a+ts))*(.65*halo(w,.018)+.19*halo(w,.11));
   col+=ice(A)*1.47*halo(w,.004);
   float edge=w-.07;
   col+=B*halo(edge,.002)*(.5+.5*sin(a*8.+t*.88));
  }
 }else if(scene==31){
  vec2 q=p;float reveal=smoothstep(.0,.48,travel);
  float snap=word>0?exp(-6.*beat):impact;
  q/=1.+.16*snap;
  float rails=word>0?1.-(float(word)-beat)/8.:.5+.45*sin(ts*1.4);
  col+=tint(.5+.38*q.x)*halo(abs(q.y)-.49,.004)*.8*(1.-smoothstep(rails*1.21,rails*1.21+.012,abs(q.x)));
  col+=tint(.5+.38*q.x)*halo(abs(q.x)-.24-1.18*rails,.014)*.67*exp(-sq(q.y*3.1))*(word>0?1.:.11);
  col+=B*halo(abs(q.y)-.49-.55*(1.-snap),.008)*snap;
  q.y*=1.+(.16+.35*build)*sq(1.-reveal);
  vec2 type=vec2(q.x/(min(ar,2.)*1.56),q.y/.91)+.5;
  float stamp=0.;
  if(all(greaterThan(type,vec2(0.)))&&all(lessThan(type,vec2(1.)))){
   vec2 tc=vec2(type.x,(float(word)+1.-type.y)/9.);
   stamp=texture(title,tc).r;
  }
  vec3 fill=ice(tint(.5+.45*sin(q.x*2.+ts)))+A*.6*halo(q.x-.8*sin(t*.82),.12);
  float edge=.15+.255*reveal;
  col+=tint(.5+.38*q.x)*.5*halo(abs(q.y)-edge,.002)*smoothstep(0.,.2,1.18-abs(q.x));
  for(int j=1;j<=3;j++){
   float J=float(j);
   vec2 under=type+vec2(.0028*J,.012*J)*(.85+.71*breath+build+1.4*snap);
   if(all(greaterThan(under,vec2(0.)))&&all(lessThan(under,vec2(1.))))
    col+=tint(.8)*.16*texture(title,vec2(under.x,(float(word)+1.-under.y)/9.)).r*(1.-stamp)*reveal;
  }
  float ticks=abs(fract(q.x*25.+.5)-.5);
  col+=ice(B)*.38*halo(ticks,.054)*halo(abs(q.y)-edge-.026,.006)*(1.-smoothstep(.65,1.24,abs(q.x)));
  col+=fill*stamp*smoothstep(.0,.08,edge-abs(q.y))*(.94+.3*hit);
  col+=B*exp(-sq(q.y*3.))*.075*n;
 }
 return col;
}
void main(){
 vec2 p=rot(-roll)*((uv-.5)*vec2(2.*ar,2.)-offset)/zoom;
 vec3 c=world(p);
 frag=vec4(film(c)*max(.48,1.-dot(p,p)*.095),1.);
}
#endif
#ifdef MESH
out vec3 position,normal,local;
out float tone,shine,material,depthFade;
out vec2 st;
vec3 knot(float u){
 float r=.88+.35*cos(u*3.+.24*sin(t*.37));
 return vec3(r*cos(2.*u),r*sin(2.*u),.51*sin(3.*u+t*.21));
}
vec3 ring(float u){return vec3(cos(u),sin(u),0.);}
vec3 face(int f,vec2 q){
 vec3 v=vec3(q*2.-1.,1.);
 if((f&1)==1)v.xz*=-1.;
 if(f/2==1)v=v.yzx;
 if(f/2==2)v=v.zxy;
 return v;
}
vec2 quad(int i){return vec2((i==1||i==2||i==4)?1.:0.,(i==2||i==4||i==5)?1.:0.);}
void main(){
 int id=gl_InstanceID,k=gl_VertexID;int faceID=k/6;
 vec2 v=quad(k%6);
 vec3 p=vec3(0.),N=vec3(0.);local=vec3(0.);st=v;shine=0.;material=0.;tone=.5;depthFade=1.;
 float ts=t*.54;
 if(scene==25||scene==30){
  int ix=(k/6)%288,iy=k/1728;
  st=(vec2(ix,iy)+v)/vec2(288.,40.);
  float u=st.x*TAU,w=st.y*TAU;
  bool chrome=scene==25;
  vec3 path=chrome?knot(u):ring(u);
  vec3 tangent=normalize(chrome?knot(u+.001)-knot(u-.001):ring(u+.001)-ring(u-.001));
  vec3 e=normalize(cross(tangent,vec3(0.,0.,1.)));
  vec3 f=cross(tangent,e);
  N=e*cos(w)+f*sin(w);
  if(chrome){
   float thickness=.223+.076*sin(4.*u+.74*t)+.042*sin(7.*u-t*.48)+.055*hit;
   p=path+N*thickness;
   mat2 xrot=rot(.48*ts+.71*build+.43*impact);
   mat2 yrot=rot(.54*cos(.44*ts)+.4);
   mat2 zrot=rot(.15*ts);
   N.xz=xrot*N.xz;N.yz=yrot*N.yz;N.xy=zrot*N.xy;
   p.xz=xrot*p.xz;
   p.yz=rot(.54*cos(.44*ts)+.4)*p.yz;p.xy=rot(.15*ts)*p.xy;
   p*=1.21+.11*breath-.19*build+.20*release;p.z+=4.78;
   material=1.;tone=.5+.46*sin(u*3.);
  }else{
   float R=.44+.105*breath+.29*build+1.82*release+.16*impact;
   p=path*(R+.038)+N*.035;
   p*=2.6/1.78;p.z+=2.6;
   tone=.5+.5*cos(u+t*.28);material=2.;
  }
 }else if(scene==29||scene==32){
  int ix=(k/6)%220,iy=k/1320;
  st=(vec2(ix,iy)+v)/vec2(220.,116.);
  float x=(st.x-.5)*11.,z=st.y*7.+1.45;
  if(scene==29){
   float s=id==0?-1.:1.;
   float y=.87+.16*cos(x*2.3+t*.72+z)+.21*sin(z*1.85-x*.73-ts);
   p=vec3(x,y*s,z);
   float fold=(.21+.53*build+.82*release+.15*hit)*sin(z*.85-ts+.43*sin(t*.41));
   // Interpolate across the fixture span so the ribbon has no hard lane boundaries.
   float lane=clamp(x*.48+1.5,0.,2.999);
   int j=int(lane);
   float lift=mix(columns[j],columns[j+1],smoothstep(0.,1.,fract(lane)));
   p.y+=s*.34*lift*sin(z*1.23-ts);
   p.xy=rot(fold+x*.066+s*.18*lift)*p.xy;
   p.y+=.12*sin(2.*x-.65*t+z)*(.51+detail);
   tone=.5+s*.42;material=3.;
  }else{
   z=.85+st.y*5.;
   float y=-.52+.08*sin(x*1.8+z*2.3-t*.64)+.054*cos(x*2.4-z*3.+ts)+.074*hit*cos(2.*x+z)+.091*release*cos(3.*x-1.52*z+ts);
   p=vec3(x,y,z);material=4.;tone=.43*sin(x)+.5;
  }
 }else{
  vec3 corner=face(faceID,v);
  local=corner;N=face(faceID,vec2(.5));
  if(scene==27){
   vec3 grid=vec3(id%8,(id/8)%8,id/64)-3.5;
   vec3 radial=normalize(grid);
   float layer=rnd(uint(id+7));float row=(grid.y+3.5)/7.;
   // Four two-cell slabs answer the actual left-to-right accents.
   float column=columns[(id%8)/2];
   float expand=sat(mix(.085+.08*sin(ts*1.12+.55*row),.93,build)+.88*impact+.27*release*(1.-release));
   float fly=smoothstep(.12*.9*row,.96,expand);
   p=corner*.105;
   p.xz=rot(fly*layer*4.)*p.xz;
   p.yz=rot(fly*(1.-layer)*3.)*p.yz;
   p+=grid*.227+radial*fly*(.41+layer*1.25);
   p.z-=column*.92*(1.-fly);
   p.y+=column*.32*(1.-fly)*sign(grid.y);
   p.xz=rot(ts*.47+.31+fly*row*1.33)*p.xz;p.yz=rot(.48+.25*sin(ts*.83))*p.yz;
   p.xy=rot(.11*cos(ts)+.58*fly)*p.xy;
   p.z+=4.12+fly*2.17;
   tone=.5+.48*sin(grid.x*.61+grid.y*.42+ts);material=5.;
   shine=.2+column*1.25+.8*halo(dot(grid,vec3(.16,.18,.11))-.71*sin(t*.97),.17);
  }else{
   bool cathedral=scene==28;
   int kinds=cathedral?5:6;
   int index=id/kinds,kind=id%kinds;
   float s=kind%2==0?-1.:1.;
   float z=mod(float(index)*2.25-t*(cathedral?.26:1.55),54.)-.38;
   float breathY=.14*sin(z*.49+ts)+.21*build;
   float width=(cathedral?2.45:2.08)+.19*cos(z*.41+ts)+.31*release;
   float height=(cathedral?1.88:1.55)+breathY;
   if(kind<2){
    p=corner*vec3(cathedral?.115:.31,(height+1.5)*.5,.24)+vec3(s*width,(height-1.42)*.5,z);
    if(cathedral)p.x-=s*p.y*.04;
   }else if(kind<4){
    p=corner*vec3(width*.54,cathedral?.082:.25,.225);
    p.x+=s*width*.5;p.z+=z;p.y+=height+(cathedral?1.5*(1.-abs(p.x)/width):.08);
   }else if(kind==4){
    p=corner*vec3(width+.3,.052,cathedral?.15:1.13)+vec3(0.,-1.42,z);
   }else{
    p=corner*vec3(.08,.051,1.13)+vec3(0.,height-.11,z);
   }
   if(!cathedral){
    p.xy=rot(.36+.83*sin(z*.173+.14*t)+.64*release)*p.xy;
    p.x*=1.+.18*cos(z*.31+t*.48);
   }
   p.x+=.38*cam*sin(t*.24+z*.13)+.29*aim.x;
   if(!cathedral)p.xy=rot(.07*sin(.35*z+ts)+.13*release*sin(.38*z-ts))*p.xy;
   if(cathedral)p.y-=.34;
   tone=.48+.34*s+.15*sin(z*.28);material=6.;
   shine=.17+.58*halo(sin(z*.32+t*.99),.36)+.35*lights[kind%4]+.54*impact;
   depthFade=exp(-max(0.,z)*.054)*smoothstep(.3,1.,z);
  }
 }
 position=p;normal=N;
 gl_Position=project(p);
}
#endif
#ifdef SURFACE
in vec3 position,normal,local;
in float tone,shine,material,depthFade;
in vec2 st;
out vec4 frag;
void main(){
 vec3 N=normalize(cross(dFdx(position),dFdy(position)));
 vec3 V=normalize(-position);
 if(material<2.5)N=normalize(normal);
 if(dot(V,N)<0.)N=-N;
 float f=pow(1.-sat(dot(V,N)),3.);
 vec3 R=reflect(-V,N);
 vec3 light=tint(tone);vec3 c=vec3(0.);
 float z=position.z;
 if(material<2.5&&material>.5){
  c=studio(R)*(.73+.4*f)*mix(vec3(.97),ice(light),.49)+light*(.045+.32*f);
  if(material>1.5)c+=ice(light)*.44*halo(sin(st.x*TAU*42.+t*1.2),.23);
  else c+=ice(A)*.31*pow(max(0.,dot(N,normalize(vec3(.42,.83,-.4)))),23.);
 }else if(material<4.5){
  vec2 q=st*vec2(66.,41.)+vec2(0.,t*.74);
  vec2 d=abs(fract(q)-.5)/max(fwidth(q),vec2(.0001));
  float ridges=exp(-d.y*d.y*1.28);
  if(material<3.5){
   float rim=pow(sat(1.-abs(dot(N,V))),2.);
   c=light*(.08+.66*rim+.72*ridges+.37*exp(-sq(d.x*1.13)))*(.63+.27*sin(position.x*1.7+z+t*.54));
   c+=ice(light)*halo(z-2.2-1.55*sin(t*.83),.097)*(.28+ridges)*(.64+hit);
   c+=studio(R)*.17;
  }else{
   c=.035*B+light*(.25+.14*f)*ridges;
   c+=mix(A,vec3(1.,.49,.18),.64)*halo(position.x,.22+z*.08)*(.24+.7*sat(N.z*2.3+.38));
  }
  c*=1.-smoothstep(2.,material>3.5?5.85:8.45,z);
  if(material>3.5&&z>4.3)discard;
 }else{
  float e=min(min(st.x,1.-st.x),min(st.y,1.-st.y));
  float fine=min(min(st.x,1.-st.x)/max(.0001,fwidth(st.x)),min(st.y,1.-st.y)/max(.0001,fwidth(st.y)));
  float edges=exp(-sq(fine*1.7));
  if(material<5.5){
   c=light*(.008+.31*max(0.,dot(N,normalize(vec3(.5,.8,-.4))))+.16*f);
   c+=studio(R)*.16+ice(light)*shine*(.89*edges+.63*halo(e,.026));
   c+=light*.73*shine*sat(-N.y);
  }else{
   float lit=halo(e,.034);
   c=light*(.018+.12*shine*f+.06*sat(N.y));
   if(scene==23){
    float slit=halo(st.x-.14,.018)*smoothstep(.2,.8,st.y);
    c+=light*(slit*(.75+shine)+.09*pow(max(0.,sin(st.x*14.+position.z)),2.));
   }else{
    c+=ice(light)*.35*halo(e,.018)*(.5+shine);
    c+=light*.1*halo(st.x-.48,.031);
   }
   c+=ice(light)*shine*(lit*1.3+.39*edges)+studio(R)*(.036+.06*f);
   c*=depthFade;
   c+=tint(.52)*.11*(1.-depthFade);
  }
 }
 frag=vec4(film(c),1.);
}
#endif
#ifdef DUST
out vec3 light;
out float opacity;
void main(){
 uint id=uint(gl_VertexID);
 float x=rnd(id+17u),y=rnd(id+291u),z=rnd(id+2216u);
 float phase=t*.29+1.23;vec3 p;
 float g=1.,w=1.;
 if(scene==24){
  // Spiral infall resolves to a Fibonacci sphere with meridional standing waves.
  float a=float(id)*2.39996323;
  float v=1.-2.*float(id)/float(gl_InstanceID+52000);
  float lat=acos(clamp(v,-1.,1.));
  float spin=a+phase+sin(3.*lat+phase)*.24;
  vec3 ball=vec3(sin(lat)*cos(spin),v,sin(lat)*sin(spin));
  float shell=.91+.115*sin(lat*11.-phase*4.)+.06*cos(5.*spin+3.*phase)*sin(lat);
  ball*=shell*(1.15+.64*release+.15*hit);
  ball.xy=rot(.34*sin(phase)+.47)*ball.xy;
  float r=(.49+2.42*pow(x,.65))*(1.-.84*build);
  float swirl=y*TAU+phase*1.4+3.*r+(z-.5)*.49;
  vec3 disk=vec3(r*cos(swirl),.16*(z-.5)+.095*cos(swirl*3.+phase),r*sin(swirl));
  disk.yz=rot(.34+.22*sin(phase*.67))*disk.yz;
  disk.xy=rot(.31*sin(phase))*disk.xy;
  float form=clamp(release*1.21+.2*breath,0.,1.);
  p=mix(disk,ball,smoothstep(x*.22,.83+.17*x,form));
  p.z+=4.65-.45*impact-.63*build;
  g=.62+2.18*pow(z,3.);w=1.88;
  g*=.72+.57*sq(cos(5.*lat+phase*2.7));
  if(length(p.xy/p.z)<.11-.062*build&&form<.19)g*=.17;
  light=tint(.5+.45*sin(a+lat*5.));
 }else if(scene==26){
  float limb=fract(z-phase*.14-.14*release);
  float arm=floor(y*4.)*PI*.5;
  float a=arm+5.6*pow(x,.56)+phase*.48+(fract(4.*y)-.5)*(.92+x)+.19*hit;
  float r=(.36+4.8*pow(x,.76))*(1.+.52*impact-.24*build);
  p=vec3(r*cos(a),(z-.5)*(.16+.48*x),r*sin(a));
  p.yz=rot(.36+.2*cam*sin(t*.17)+.47*release)*p.yz;
  p.xy=rot(-.39+.08*sin(t*.17))*p.xy;
  p.z+=5.82-1.6*release-.84*build;
  if(y<.19)p=vec3((x-.5)*9.,(y/.19-.5)*6.,.6+limb*8.);
  vec2 center=vec2(-.43+.28*cos(.23*t),.15+.09*sin(.17*t));
  vec2 satPos=center+vec2(.61*cos(t*.28*.66),.29*sin(t*.28*.66)-.26);
  float d=distance(1.78*p.xy/p.z,center);
  g=(1.1+3.3*pow(rnd(id+847u),4.))*smoothstep(.31,.38,d-.09*build-.19*release);
  g*=smoothstep(.073,.092,distance(1.78*p.xy/p.z,satPos));
  g*=smoothstep(.58,1.3,p.z)*(1.-smoothstep(7.7,8.6,p.z));
  w=1.95+.58*high+.76*impact;
  light=tint(y);
 }else{
  p=vec3(8.*(x-.5),4.*(y-.5),1.25+5.7*z);
  p.y+=.31*sin(x*23.+phase+z*2.);
  p.x+=.28*cos(phase+z*2.7);
  g=.12+.34*pow(x,4.);w=1.06;light=tint(y);
 }
 gl_Position=project(p);
 gl_PointSize=clamp((1.+z*2.8)*3.3/max(.2,p.z)*w*.002/pixel,1.3,10.);
 opacity=g*min(1.15,.003/pixel)*(.56+.44*detail)*(.49+.52*exp(-abs(p.z-3.)));
 light=mix(light,vec3(1.),.44*z);
}
#endif
#ifdef SPARK
in vec3 light;
in float opacity;
out vec4 frag;
void main(){
 vec2 d=gl_PointCoord-.5;
 float i=exp(-19.*dot(d,d));
 frag=vec4(light*opacity*i,1.);
}
#endif
#ifdef VOLUME
in vec2 uv;
out vec4 frag;
void main(){
 vec2 p=rot(-roll)*((uv-.5)*vec2(2.*ar,2.)-offset)/zoom;
 vec3 c=vec3(0.);
 float h=mist(p*3.+vec2(t*.06,t*.13));
 for(int i=0;i<4;i++){
  float u=float(i)/3.,s=u*2.-1.;
  vec2 root=vec2(1.21*s,.86-.24*abs(s));
  float v=s*(.76-.86*build+.38*release)+.36*sin(t*.71+u*TAU)*(.54+cam);
  v+=aim[i]*.62;
  vec2 target=vec2(v,-.89);
  vec2 n=normalize(target-root);
  float b=dot(p-root,n),dist=abs(dot(p-root,vec2(-n.y,n.x)));
  float width=.01+b*(.094+.022*breath+.032*release);
  float ray=halo(dist,width)*smoothstep(-.01,.04,b)*exp(-1.1*b);
  float cone=1.-smoothstep(.5,1.7,dist/max(.001,width));
  float flare=halo(length(p-root),.022);
  float pool=halo(length((p-target)*vec2(1.,6.)),.114);
  c+=mix(tint(u),vec3(.86,.95,1.),.19)*(.58+.84*lights[i]+.39*hit)*
    ((cone*.75+.29)*ray*(.75+.62*h)+flare+.22*pool);
 }
 frag=vec4(c,1.);
}
#endif
