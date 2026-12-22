// Linear masks: R/G control light and palette, final intensity is governed downstream.
uniform int scene;
uniform float time, detail, energy, beat, bass, top, drive, aspect, pix, scale, angle;
uniform vec2 offset;
uniform sampler2D audioData;
const float PI=3.14159265, TAU=6.2831853;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float sq(float x){return x*x;}
float hash(float n){uint x=floatBitsToUint(n);x=((x>>16u)^x)*0x7feb352du;x=((x>>15u)^x)*0x846ca68bu;return float((x>>16u)^x)/4294967296.;}
float scope(float x){return texture(audioData,vec2(clamp(x,.001,.999),.5)).r;}
float band(float x){return texture(audioData,vec2(clamp(x,.001,.999),.5)).b;}
#ifdef FRAG
in vec2 uv;
out vec4 frag;
float ink(float d,float w){
 d=abs(d);float h=max(.00065,pix*.56)+w;
 return .84*exp(-sq(d/h))+.26*exp(-d/(4.*h))+.082*exp(-d/(17.*h));
}
float seg(vec2 p,vec2 a,vec2 b){
 vec2 v=b-a;return length(p-a-v*clamp(dot(p-a,v)/max(dot(v,v),.000001),0.,1.));
}
float polygon(vec2 p,float n){
 float g=TAU/n;return cos(mod(atan(p.y,p.x)+g*.5,g)-g*.5)*length(p);
}
vec2 proj(vec3 a,float t){
 a.xz=rot(t*.73)*a.xz;a.yz=rot(t*.41+.4)*a.yz;
 return 1.26*a.xy/(3.35-a.z);
}
float field(vec3 p){
 float s=3.9+detail*2.;
 vec3 q=p*s+vec3(0.,time*.65,time*.4);
 return max(abs(dot(sin(q),cos(q.yzx))-.22*sin(time))-.14,length(p)-.79);
}
void main(){
 vec2 p=rot(-angle)*((uv-.5)*vec2(2.*aspect,2.)-offset)/scale;
 float t=time,r=length(p),a=atan(p.y,p.x),v=0.,h=.5+.36*sin(a+t*.28);
 if(scene==0){
  vec2 q=rot(.14*sin(.42*t))*p;
  float z=max(polygon(q,6.),.001),u=log(z)*2.65-t*1.35;
  float f=abs(fract(u)-.5)*z/2.65;
  float rail=abs(sin((atan(q.y,q.x)-PI/6.)*3.)*z)/3.;
  v=(ink(f,.002)+.38*ink(rail,.001))*smoothstep(.028,.37,z)*(.66+.26*cos(floor(u)*1.7));
  v+=.36*ink(f-.024*z,.0004)*smoothstep(.25,1.,z);
  h=.5+.46*cos(floor(u)*.86);
 }else if(scene==1){
  float y=abs(p.y+.09);vec2 q=vec2(p.x+sin(t*.4)*.36,1.)/max(y,.002);
  q.y+=t*1.1;
  vec2 f=abs(fract(q*vec2(1.7+detail,1.35))-.5);
  v=(ink(f.x*y*.4,.0008)+ink(f.y*y*y*.74,.001))*smoothstep(.035,.38,y)*(p.y<-.09?.83:.19);
  v+=.74*ink(y,.001)+ink(length(vec2(p.x,p.y+.09))-.38,.003)*smoothstep(-.1,-.04,p.y);
  h=smoothstep(-.6,.33,p.y);
 }else if(scene==2){
  float u=r*(3.3+detail*3.)-t*1.1-beat*.055;
  float f=fract(u);v=ink((f-.25)*.21,.002+.003*bass)*(.55+.4*cos(floor(u)*1.6));
  v+=ink((f-.38)*.21,.0004)*.28;
  v*=smoothstep(.04,.25,r)*(1.-smoothstep(1.05,1.68,r));h=.5+.43*sin(floor(u)*.89+t);
 }else if(scene==3){
  for(int j=0;j<3;j++){
   float b=float(j);
   for(int i=0;i<8;i++){
    vec3 n=vec3(i&1,(i>>1)&1,(i>>2)&1)*2.-1.;
    vec3 g=n*(.88-b*.21);
    for(int k=0;k<3;k++){
     if(n[k]<0.)continue;vec3 e=g;e[k]*=-1.;
     v+=ink(seg(p,proj(g,t+b*.45),proj(e,t+b*.45)),.0016)*(.92-b*.3);
    }
   }
  }
  h=.5+p.y*.55;
 }else if(scene==4){
  vec2 q=abs(p);
  for(int i=0;i<16;i++){
   float n=float(i),x=.21+.089*n;
   float y=.15+.47*(1.+cos(n*.41+t*1.24))*.5+.07*bass;
   float d=seg(q,vec2(x,.018),vec2(x,y));
   v+=ink(d,.0025+.0015*detail)*(.48+.42*cos(.52*n-t*1.75));
   v+=ink(seg(q,vec2(x,y),vec2(x+.035,y+.035)),.001)*.36;
  }h=.4+.53*cos(p.x*3.+t);
 }else if(scene==5){
  for(int i=0;i<14;i++){
   float n=float(i)*.077;vec2 q=rot(.4*t+n*.53)*p;
   float d=mix(polygon(q,3.),polygon(q,6.),.5+.49*sin(.77*t+n*3.));
   v+=ink(d-.13-.49*n,.001)*(.5+.43*sin(n*6.-t*1.6));
  }h=.5+.45*cos(a*3.+t);
 }else if(scene==12){
  vec2 q=p*1.36;float d=length(q);
  for(int i=1;i<=5;i++){
   float f=float(i);q+=.32/f*cos(f*q.yx*2.7+t*.62+vec2(f,1.7));
  }
  float m=dot(q,vec2(.83,.63))+.26*sin(t*.4+q.x*3.);
  float z=.83+.11*sin(3.*a+.83*t)+.07*cos(5.*a-.65*t)+.09*bass;
  float b=abs(cos(6.*m+.5*d));
  v=(pow(b,19.)+.24*pow(b,3.)+.15*(1.-d))*smoothstep(0.,.26,z-d);
  v+=.7*ink((z-d)*.37,.002);
  h=.5+.48*sin(4.*m);
 }else if(scene==13){
  for(int i=0;i<26;i++){
   float n=float(i)/25.,x=p.x;
   float y=.39*sin(2.2*x+t+n*1.9)+.17*cos(3.2*x-t*.66+n*2.3)+.32*(n-.5);
   v+=ink((p.y-y)*.77,.0005)*(.08+.27*pow(abs(2.*n-1.),3.));
  }h=.5+.45*sin(2.*p.x+.35*t);
 }else if(scene==14){
  float da=length(p+vec2(.55+.23*sin(t*.52),.17*sin(t*.87)));
  float db=length(p-vec2(.55+.23*sin(t*.52),.17*sin(t*.87)));
  float s=26.+detail*34.;
  float x=sin(da*s-t*1.5)+sin(db*s+t*1.1);
  v=pow(abs(x)*.5,6.)*1.16+.26*ink(abs(da-db)-.8,.002);
  h=.5+.43*cos((da+db)*6.-t);
 }else if(scene==15){
  vec3 o=vec3(p,1.1);o.xz=rot(t*.22)*o.xz;vec3 rd=vec3(0.,0.,-1.);rd.xz=rot(t*.22)*rd.xz;
  float ray=0.;
  if(r<.8)for(int i=0;i<57;i++){
   vec3 q=o+ray*rd;float d=field(q);
   if(d<.003){
    vec2 e=vec2(.002,0.);
    vec3 n=normalize(vec3(field(q+e.xyy),field(q+e.yxy),field(q+e.yyx))-d);
    v=(.19+.78*pow(1.-abs(dot(rd,n)),2.)+.82*pow(abs(dot(n,normalize(vec3(.4,.8,-.4)))),9.))*(1.3-.59*ray);
    h=.5+.48*n.y;break;
   }
   ray+=max(.001,min(d*.122,max(.005,length(q)-.79)));if(ray>2.)break;
  }
 }else if(scene==16){
  for(int i=0;i<10;i++){
   float n=float(i)*.1;
   vec2 q=rot(.37*t+n*2.3)*p;
   q.x*=1.24+.85*sin(n*2.+t*.67);
   float b=length(q)-.64-.03*sin(a*3.+t);
   v+=ink(b,.0015)*(.4+.37*cos(a+t*.54+n*6.));
  }
  h=.5+.45*sin(a+.45*t);v+=.09*exp(-r*3.);
 }else if(scene==17){
  vec2 q=rot(t*.13)*p;
  float z=.15*sin(3.*q.x+t)*cos(3.*q.y-t*.81)+.07*sin(6.*r-t);
  vec2 f=abs(fract((q+vec2(z,-z)*.74)*(6.+detail*9.))-.5);
  v=ink(min(f.x,f.y)*.085,.00065)*(.51+2.6*z)*(1.-smoothstep(.69,.94,r+.4*z));
  h=smoothstep(-.12,.12,z);
 }else if(scene==18){
  float x=p.x/3.+.5;
  float y=scope(x)*.52+.08*sin(p.x*5.-t)*cos(1.4*p.x+t*.7);
  float aa=clamp(fwidth(y),.001,.16);
  v=ink((p.y-y)/(1.+aa*24.),.002)*smoothstep(.0,.08,min(x,1.-x));
  v+=.19*ink(p.y+y*.6,.001)*smoothstep(.05,.4,min(x,1.-x));h=x;
 }else if(scene==19){
  float x=abs(a/PI),w=scope(x),m=band(x);
  float rad=.53+.055*cos(5.*a+t)+.15*w;
  v=ink((r-rad)/(1.+min(.08,fwidth(rad))*18.),.003)+.31*ink(r-.38,.001);
  v+=.68*ink(sin(a*96.)*.02,.001)*smoothstep(.61,.63,r)*(1.-smoothstep(.66+.24*m,.69+.24*m,r));h=x;
 }else if(scene==21){
  for(int i=0;i<32;i++){
   float n=float(i)/32.,x=p.x/(1.68+1.6*n)+.5;
   float y=.48-1.21*n+.11*cos(9.*x+t*.9+n*6.)+.05*sin(17.*x+n*7.-t);
   y+=.36*band(x)*(.45+.44*sin(n*4.-t))+.09*bass;
   v=v*smoothstep(-.045,.0,p.y-y)+ink(p.y-y,.001)*smoothstep(0.,.075,min(x,1.-x))*(.25+.71*n);
  }h=.5-.59*p.y;
 }
 v*=.83+.24*detail+.24*top+.13*drive;
 frag=vec4(clamp(v,0.,1.4),clamp(h,0.,1.),0.,1.);
}
#endif
#ifdef POINTS
out float weight;
out float tone;
void main(){
 float id=float(gl_VertexID),u=hash(id+.33),v=hash(id+74.),w=hash(id+192.);
 float t=time,x=u*3.8-1.9,y=0.,z=v*2.-1.;
 float k=.45+.55*w;float a=TAU*u;
 if(scene==6){
  x=fract(u+t*.046*(1.+v))*4.2-2.1;
  y=.35*sin(2.*x+t*.61+v*2.)+.13*cos(3.*x-t*.35)+.61*(v-.5)+.07*(w-.5);
  k*=(.34+.42*pow(abs(v*2.-1.),3.))*(1.-smoothstep(1.82,2.1,abs(x)));
 }else if(scene==7 || scene==11){
  x=(mod(id,216.)/216.-.5)*4.;z=floor(id/216.)/90.-.5;
  if(scene==7)y=.22*sin(3.*x+t+z*2.)+.24*cos(x*2.-t*.7+z*4.)+.58*z;
  else y=-.45+.53*z+.18*sin(3.*x+t*.51+z)*cos(z*7.+t*.72)+.15*sin(6.*z-t+x)+.12*cos(5.*x+7.*z);
  k=.5+.35*cos(z*4.+t);
 }else if(scene==8){
  float n=floor(v*5.);a+=t*.5;
  vec2 q=rot(.63*n+t*.19)*vec2(cos(a),sin(a)*.38)*(.72+.16*w);
  x=q.x;y=q.y;z=.66*sin(a);k*=.42+.4*cos(a+t*.8+n);
 }else if(scene==9){
  z=fract(w+t*.18);
  float r=(.061+.33*v)/(1.08-z);
  x=r*cos(a);y=r*sin(a);k*=z*z*1.35*(1.-smoothstep(.88,1.,z));
 }else if(scene==10){
  float b=fract(t*.26+floor(v*3.)/3.);
  float r=.065+(1.-sq(1.-b))*(.62+w*.86)+.14*drive;
  a+=.23*b; x=r*cos(a);y=r*sin(a);z=w-.5;k*=(1.-b)*smoothstep(0.,.16,b);
 }else if(scene==20){
  float j=mod(id,4096.)/4096.;a=TAU*j;
  vec2 xy=texture(audioData,vec2(j,.5)).rg;
  vec2 q=rot(t*.16)*(vec2(.72*cos(3.*a+.47*t),.55*sin(2.*a))+.36*xy);
  x=q.x;y=q.y;z=0.;k=.55+.35*sin(a+t);
 }else{
  float g=band(u)*.85+.22+.16*cos(12.*u+t);
  x=(u-.5)*3.25;y=(v-.5)*g*1.66+.08*sin(x*2.+t);
  z=w-.5;k*=.58+.33*cos(11.*v+t);
 }
 float depth=1./(1.-z*.42);
 vec2 p=rot(angle)*vec2(x,y)*depth*scale+offset;
 gl_Position=vec4(p.x/aspect,p.y,0.,1.);
 gl_PointSize=clamp((.003+.005*w)*depth/pix,2.4,14.);
 weight=(.8+.35*detail+.31*top+.2*drive)*k*min(1.95,.018/pix)*(scene==9||scene==10?1.9:1.);tone=.5+.45*cos(2.1*x+1.5*y+t*.33);
}
#endif
