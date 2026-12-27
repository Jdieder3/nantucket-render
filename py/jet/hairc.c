// strands that remember how they were combed. gcc -O3 -march=native -ffast-math -shared -fPIC -fopenmp -o libhair.so hairc.c -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float F;
static inline F mx(F a,F b){return a>b?a:b;} static inline F mn(F a,F b){return a<b?a:b;}
// balls to stay out of: nb x (centre 3, axes 3x3 (rows, already divided by radius), pad). a point is inside when |A(p-c)|<1
static inline int outof(F*p,const F*B,int nb,F lay,F*n){int hit=0;for(int b=0;b<nb;b++){const F*q=B+13*b;F d[3]={p[0]-q[0],p[1]-q[1],p[2]-q[2]};F a[3]={q[3]*d[0]+q[4]*d[1]+q[5]*d[2],q[6]*d[0]+q[7]*d[1]+q[8]*d[2],q[9]*d[0]+q[10]*d[1]+q[11]*d[2]};F l=sqrtf(a[0]*a[0]+a[1]*a[1]+a[2]*a[2])+1e-9f;F g[3]={(q[3]*a[0]+q[6]*a[1]+q[9]*a[2])/l,(q[4]*a[0]+q[7]*a[1]+q[10]*a[2])/l,(q[5]*a[0]+q[8]*a[1]+q[11]*a[2])/l};F gl=sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2])+1e-9f;F dist=(l-1)/gl-lay*q[12];if(dist<0){for(int k=0;k<3;k++){n[k]=g[k]/gl;p[k]-=n[k]*dist;}hit=1;}}return hit;}
/* ns strands, m points. p,o: now and one substep ago. rest: combed shape in the head's own frame. H0,H1: head frame (3x4) at start and end of the frame. stiff per point (ns*m). len per segment.
   nsub substeps of a 1/30 s frame. wind: mean wind (3), gust: field strength, t: time */
void step(int ns,int m,F*p,F*o,const F*rest,const F*H0,const F*H1,const F*stiff,const F*bend,const F*seg,const F*lay,int nb,const F*B0,const F*B1,int nsub,F grav,F drag,F fric,const F*wind,F gust,F t,F dt){
 F h=dt/nsub;
 #pragma omp parallel for schedule(dynamic,16)
 for(int s=0;s<ns;s++){F*P=p+3*m*s,*O=o+3*m*s;const F*R=rest+3*m*s;F ph=s*1.7f;
  for(int q=1;q<=nsub;q++){F u=(F)q/nsub;F H[12];for(int k=0;k<12;k++)H[k]=H0[k]+(H1[k]-H0[k])*u;F Bq[13*24];for(int k=0;k<13*nb;k++)Bq[k]=B0[k]+(B1[k]-B0[k])*u;
   F tt=t+dt*u;
   for(int i=2;i<m;i++){F*x=P+3*i,*y=O+3*i;F v[3]={(x[0]-y[0])/h,(x[1]-y[1])/h,(x[2]-y[2])/h};F g1=sinf(x[0]*7+tt*3.1f+ph*.13f)*cosf(x[2]*9-tt*2.3f),g2=sinf(x[1]*8+tt*2.7f)*cosf(x[2]*6+tt*3.7f+ph*.1f),g3=sinf(x[0]*9-tt*3.3f+x[1]*5);F W[3]={wind[0]+gust*g1,wind[1]+gust*g2,wind[2]+gust*.5f*g3};F k=drag;F sp=sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);k*=1+.12f*sp;F e=1/(1+k*h);
    y[0]=x[0];y[1]=x[1];y[2]=x[2];for(int c=0;c<3;c++){v[c]=(v[c]+k*h*W[c])*e;}v[2]-=grav*h;for(int c=0;c<3;c++)x[c]+=v[c]*h;}
   F T[3*64];for(int i=0;i<m;i++){const F*r=R+3*i;T[3*i]=H[0]*r[0]+H[1]*r[1]+H[2]*r[2]+H[3];T[3*i+1]=H[4]*r[0]+H[5]*r[1]+H[6]*r[2]+H[7];T[3*i+2]=H[8]*r[0]+H[9]*r[1]+H[10]*r[2]+H[11];}
   for(int i=0;i<2;i++)for(int c=0;c<3;c++){O[3*i+c]=P[3*i+c];P[3*i+c]=T[3*i+c];}
   for(int it=0;it<3;it++){
    for(int i=2;i<m;i++){F a=stiff[s*m+i];a=1-powf(1-a,1.f/3);for(int c=0;c<3;c++)P[3*i+c]+=(T[3*i+c]-P[3*i+c])*a;}
    // keep the bend it was combed with: the next piece wants to leave at the angle it has in the combed shape, turned with the piece before
    for(int i=2;i<m;i++){F a[3],b[3],A[3],BB[3];for(int c=0;c<3;c++){a[c]=P[3*(i-1)+c]-P[3*(i-2)+c];A[c]=T[3*(i-1)+c]-T[3*(i-2)+c];BB[c]=T[3*i+c]-T[3*(i-1)+c];}
      F la=1/(sqrtf(a[0]*a[0]+a[1]*a[1]+a[2]*a[2])+1e-9f),lA=1/(sqrtf(A[0]*A[0]+A[1]*A[1]+A[2]*A[2])+1e-9f);for(int c=0;c<3;c++){a[c]*=la;A[c]*=lA;}
      // rotate BB by the turn A->a
      F w[3]={A[1]*a[2]-A[2]*a[1],A[2]*a[0]-A[0]*a[2],A[0]*a[1]-A[1]*a[0]},cs=A[0]*a[0]+A[1]*a[1]+A[2]*a[2];F k=1/(1+mx(cs,-.95f));F wb=w[0]*BB[0]+w[1]*BB[1]+w[2]*BB[2];b[0]=BB[0]*cs+(w[1]*BB[2]-w[2]*BB[1])+w[0]*wb*k;b[1]=BB[1]*cs+(w[2]*BB[0]-w[0]*BB[2])+w[1]*wb*k;b[2]=BB[2]*cs+(w[0]*BB[1]-w[1]*BB[0])+w[2]*wb*k;
      F e=bend[s*m+i];for(int c=0;c<3;c++){F g=P[3*(i-1)+c]+b[c];P[3*i+c]+=(g-P[3*i+c])*e;}}
    for(int i=2;i<m;i++){F n[3];if(outof(P+3*i,Bq,nb,lay[s*m+i],n)&&it==2){F*x=P+3*i,*y=O+3*i;F v[3]={x[0]-y[0],x[1]-y[1],x[2]-y[2]};F vn=v[0]*n[0]+v[1]*n[1]+v[2]*n[2];for(int c=0;c<3;c++){F tg=v[c]-n[c]*vn;y[c]=x[c]-(tg*(1-fric)+n[c]*mx(vn,0));}}}
    // length, root to tip
    for(int i=2;i<m;i++){F d[3];for(int c=0;c<3;c++)d[c]=P[3*i+c]-P[3*(i-1)+c];F l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-9f,L=seg[s*m+i-1],f=(L-l)/l;for(int c=0;c<3;c++){P[3*i+c]+=d[c]*f;if(it==2)O[3*i+c]+=d[c]*f*.88f;}}
   }}}}
/* fill: nh hairs from ns guides. gi 3 guides each, gw weights, off: root offset in head frame (3), clump: id of its lock, kc how tightly, amp frizz, fr freq, lenf length factor. out nh*m2*3 */
void fill(int nh,int m2,F*out,int m,const F*g,const int*gi,const F*gw,const F*root,const F*H,const int*ci,const F*cl,const F*amp,const F*fr,const F*lenf,const F*rnd,F t,F wob){
 #pragma omp parallel for schedule(static)
 for(int h=0;h<nh;h++){F*o=out+3*m2*h;const F*r=root+3*h;F R0[3]={H[0]*r[0]+H[1]*r[1]+H[2]*r[2]+H[3],H[4]*r[0]+H[5]*r[1]+H[6]*r[2]+H[7],H[8]*r[0]+H[9]*r[1]+H[10]*r[2]+H[11]};
  int lead=ci[h];const F*rl=root+3*lead;F RL[3]={H[0]*rl[0]+H[1]*rl[1]+H[2]*rl[2]+H[3],H[4]*rl[0]+H[5]*rl[1]+H[6]*rl[2]+H[7],H[8]*rl[0]+H[9]*rl[1]+H[10]*rl[2]+H[11]};
  for(int j=0;j<m2;j++){F s=(F)j/(m2-1),x=s*lenf[h]*(m-1);int i=(int)mn(x,m-2);F f=x-i;F a[3]={0,0,0},b[3]={0,0,0};
   for(int k=0;k<3;k++){const F*G=g+3*m*gi[3*h+k],*L=g+3*m*gi[3*lead+k];F w=gw[3*h+k],wl=gw[3*lead+k];
     // smooth through the guide's points
     int i0=i>0?i-1:0,i3=i+2<m?i+2:m-1;F c0=-.5f*f+f*f-.5f*f*f*f,c1=1-2.5f*f*f+1.5f*f*f*f,c2=.5f*f+2*f*f-1.5f*f*f*f,c3=-.5f*f*f+.5f*f*f*f;
     for(int c=0;c<3;c++){a[c]+=w*(G[3*i0+c]*c0+G[3*i+c]*c1+G[3*(i+1)+c]*c2+G[3*i3+c]*c3-G[c]);b[c]+=wl*(L[3*i0+c]*c0+L[3*i+c]*c1+L[3*(i+1)+c]*c2+L[3*i3+c]*c3-L[c]);}}
   F q=s*s*(3-2*s),kc=cl[h]*(q*.85f+.15f*s);if(lead==h)kc=0;
   F e=amp[h]*(.15f+.85f*s)*mn(1,s*6);const F*z=rnd+6*h;F A=fr[h]*s*lenf[h];F n[3]={e*(sinf(A+z[0])+.45f*sinf(2.3f*A+z[3])),e*(sinf(A*1.1f+z[1])+.45f*sinf(2.1f*A+z[4])),e*(sinf(A*.93f+z[2])+.45f*sinf(2.6f*A+z[5]))};
   for(int c=0;c<3;c++)o[3*j+c]=(R0[c]+a[c])*(1-kc)+(RL[c]+b[c]+(R0[c]-RL[c])*(1-q)*.35f)*kc+n[c];}}}
