// Maia-3 (Chessformer) inference for WebAssembly SIMD. One position at a time.
#include <wasm_simd128.h>
#include <stdint.h>
#include <stddef.h>
typedef v128_t V;
#define EXP(n) __attribute__((export_name(n)))
extern unsigned char __heap_base;
static uintptr_t top=0;
void*memset(void*d,int c,size_t n){char*p=d;while(n--)*p++=c;return d;}
void*memcpy(void*d,const void*s,size_t n){char*p=d;const char*q=s;while(n--)*p++=*q++;return d;}
EXP("alloc") void* alloc(int n){if(!top)top=((uintptr_t)&__heap_base+63)&~63u;uintptr_t p=top;top=(top+n+63)&~63u;int need=(int)((top+65535)>>16)-__builtin_wasm_memory_size(0);if(need>0&&__builtin_wasm_memory_grow(0,need)==(size_t)-1)return 0;return(void*)p;}
static inline V sp(float x){return wasm_f32x4_splat(x);}
static inline V vexp(V x){
 x=wasm_f32x4_max(wasm_f32x4_min(x,sp(88.f)),sp(-87.f));V n=wasm_f32x4_nearest(wasm_f32x4_mul(x,sp(1.44269504088896f)));
 x=wasm_f32x4_sub(wasm_f32x4_sub(x,wasm_f32x4_mul(n,sp(0.693359375f))),wasm_f32x4_mul(n,sp(-2.12194440e-4f)));
 V y=sp(1.9875691500e-4f);
#define H(c) y=wasm_f32x4_add(wasm_f32x4_mul(y,x),sp(c));
 H(1.3981999507e-3f)H(8.3334519073e-3f)H(4.1665795894e-2f)H(1.6666665459e-1f)H(5.0000001201e-1f)H(1.f)H(1.f)
 return wasm_f32x4_mul(y,(V)wasm_i32x4_shl(wasm_i32x4_add(wasm_i32x4_trunc_sat_f32x4(n),wasm_i32x4_splat(127)),23));}
// exact GELU: x*Phi(x)
static inline V vgelu(V x){
 V z=wasm_f32x4_mul(x,sp(0.70710678118f)),a=wasm_f32x4_abs(z),t=wasm_f32x4_div(sp(1.f),wasm_f32x4_add(sp(1.f),wasm_f32x4_mul(a,sp(0.3275911f)))),y=sp(1.061405429f);
#define G(c) y=wasm_f32x4_add(wasm_f32x4_mul(y,t),sp(c));
 G(-1.453152027f)G(1.421413741f)G(-0.284496736f)G(0.254829592f)
 y=wasm_f32x4_mul(wasm_f32x4_mul(y,t),vexp(wasm_f32x4_neg(wasm_f32x4_mul(a,a))));   // erfc(|z|)
 V e=wasm_f32x4_sub(sp(1.f),y);e=wasm_v128_or(e,wasm_v128_and(z,wasm_i32x4_splat(0x80000000)));
 return wasm_f32x4_mul(wasm_f32x4_mul(x,sp(.5f)),wasm_f32x4_add(sp(1.f),e));}
static void gelu(float*x,int n){for(int i=0;i<n;i+=4)wasm_v128_store(x+i,vgelu(wasm_v128_load(x+i)));}
// weights packed in panels of 8 outputs
typedef struct{int o,k;float*w,*b;}Lin;
static float zero8[8];
static void lin(const Lin*L,const float*X,int n,float*Y){
 int K=L->k,O=L->o;
 for(int p=0;p<O;p+=8){const float*W=L->w+(size_t)p*K;V b0=wasm_v128_load(L->b?L->b+p:zero8),b1=wasm_v128_load(L->b?L->b+p+4:zero8);int r=0;
  for(;r+4<=n;r+=4){const float*x0=X+r*K,*x1=x0+K,*x2=x1+K,*x3=x2+K;V a0=b0,a1=b1,c0=b0,c1=b1,d0=b0,d1=b1,e0=b0,e1=b1;const float*w=W;
   for(int k=0;k<K;k++,w+=8){V u=wasm_v128_load(w),v=wasm_v128_load(w+4),s;
    s=wasm_v128_load32_splat(x0+k);a0=wasm_f32x4_add(a0,wasm_f32x4_mul(s,u));a1=wasm_f32x4_add(a1,wasm_f32x4_mul(s,v));
    s=wasm_v128_load32_splat(x1+k);c0=wasm_f32x4_add(c0,wasm_f32x4_mul(s,u));c1=wasm_f32x4_add(c1,wasm_f32x4_mul(s,v));
    s=wasm_v128_load32_splat(x2+k);d0=wasm_f32x4_add(d0,wasm_f32x4_mul(s,u));d1=wasm_f32x4_add(d1,wasm_f32x4_mul(s,v));
    s=wasm_v128_load32_splat(x3+k);e0=wasm_f32x4_add(e0,wasm_f32x4_mul(s,u));e1=wasm_f32x4_add(e1,wasm_f32x4_mul(s,v));}
   float*y=Y+r*O+p;wasm_v128_store(y,a0);wasm_v128_store(y+4,a1);wasm_v128_store(y+O,c0);wasm_v128_store(y+O+4,c1);wasm_v128_store(y+2*O,d0);wasm_v128_store(y+2*O+4,d1);wasm_v128_store(y+3*O,e0);wasm_v128_store(y+3*O+4,e1);}
  for(;r<n;r++){const float*x=X+r*K,*w=W;V a0=b0,a1=b1;for(int k=0;k<K;k++,w+=8){V s=wasm_v128_load32_splat(x+k);a0=wasm_f32x4_add(a0,wasm_f32x4_mul(s,wasm_v128_load(w)));a1=wasm_f32x4_add(a1,wasm_f32x4_mul(s,wasm_v128_load(w+4)));}
   wasm_v128_store(Y+r*O+p,a0);wasm_v128_store(Y+r*O+p+4,a1);}}}
static float dot1(const float*a,int n){V s=sp(0);for(int i=0;i<n;i+=4){V v=wasm_v128_load(a+i);s=wasm_f32x4_add(s,wasm_f32x4_mul(v,v));}return wasm_f32x4_extract_lane(s,0)+wasm_f32x4_extract_lane(s,1)+wasm_f32x4_extract_lane(s,2)+wasm_f32x4_extract_lane(s,3);}
static void rms(float*x,int D,const float*g){for(int r=0;r<64;r++,x+=D){V s=sp(1.f/__builtin_sqrtf(dot1(x,D)/D+1.1920929e-07f));for(int i=0;i<D;i+=4)wasm_v128_store(x+i,wasm_f32x4_mul(wasm_f32x4_mul(wasm_v128_load(x+i),s),wasm_v128_load(g+i)));}}
static void ln(float*x,int n,const float*g,const float*b){float m=0,v=0;for(int i=0;i<n;i++)m+=x[i];m/=n;for(int i=0;i<n;i++){x[i]-=m;v+=x[i]*x[i];}v=1.f/__builtin_sqrtf(v/n+1e-5f);for(int i=0;i<n;i++)x[i]=x[i]*v*g[i]+b[i];}
// ---- model ----
typedef struct{Lin qkv,out,s1,s2,s3,f1,f2;float*g1,*b1,*g2,*b2,*n1,*n2;}Blk;
static int D,HN,GS,PS,GI,NB,HD;static float*elo_lo,*elo_hi,*shared;static Lin tokp,sqf,sqt,promo;static Blk B[8];static float*lg,*lb;
static float*A0,*A1,*A2,*A3,*BI,*SC;
static const int8_t*qp;static const float*fp;
static int pad8(int o){return(o+7)&~7;}
static Lin rl(int o,int k,int bias){Lin L;L.o=o;L.k=k;int O=pad8(o);L.w=alloc(O*k*4);for(int i=0;i<O*k;i++)L.w[i]=0;
 for(int r=0;r<o;r++){float s=fp[r];const int8_t*q=qp+(size_t)r*k;float*w=L.w+(size_t)(r&~7)*k+(r&7);for(int j=0;j<k;j++)w[j*8]=q[j]*s;}
 qp+=(size_t)o*k;fp+=o;L.b=0;if(bias){L.b=alloc(O*4);for(int i=0;i<O;i++)L.b[i]=i<o?fp[i]:0;fp+=o;}L.o=O;return L;}
static float*rv(int n){float*p=alloc(n*4+16);for(int i=0;i<n;i++)p[i]=fp[i];fp+=n;return p;}
EXP("init") int init(const int8_t*q,const float*f,int d,int h,int gs,int ps,int gi,int nb){
 qp=q;fp=f;D=d;HN=h;GS=gs;PS=ps;GI=gi;NB=nb;HD=d/h;
 elo_lo=rv(128);elo_hi=rv(128);
 {shared=alloc(4096*GS*4);for(int r=0;r<4096;r++){float s=fp[r];for(int j=0;j<GS;j++)shared[r*GS+j]=qp[r*GS+j]*s;}qp+=4096*GS;fp+=4096;}
 tokp=rl(D,352,1);
 for(int i=0;i<NB;i++){Blk*b=B+i;b->qkv=rl(3*D,D,0);b->out=rl(D,D,0);if(PS){b->s1=rl(PS,D,1);b->s2=rl(GI,64*PS,1);}else b->s2=rl(GI,D,1);b->g1=rv(GI);b->b1=rv(GI);b->s3=rl(HN*GS,GI,1);b->g2=rv(HN*GS);b->b2=rv(HN*GS);b->f1=rl(2*D,D,1);b->f2=rl(D,2*D,1);b->n1=rv(D);b->n2=rv(D);}
 lg=rv(D);lb=rv(D);sqf=rl(D,D,0);sqt=rl(D,D,0);promo=rl(4,D,0);
 A0=alloc(64*D*4);A1=alloc(64*D*3*4);A2=alloc(64*D*2*4);A3=alloc(64*D*4);BI=alloc(16+HN*GS*4+GI*4+64*352*4+64*64*4);SC=alloc(4352*4);return A0&&A1&&A2&&A3&&BI&&SC;}
EXP("scores") float* scores(void){return SC;}
EXP("fend") const void* fend(void){return fp;}
EXP("run") void run(const uint8_t*tok,float elo){  // tok: 64*96 zeros and ones
 float*T=BI+HN*GS+GI+4;float wl=elo/5000.f,wh=1-wl;
 for(int s=0;s<64;s++){for(int j=0;j<96;j++)T[s*352+j]=tok[s*96+j];for(int j=0;j<128;j++)T[s*352+96+j]=T[s*352+224+j]=wl*elo_lo[j]+wh*elo_hi[j];}
 float*x=A0;lin(&tokp,T,64,x);
 for(int l=0;l<NB;l++){Blk*b=B+l;float*g=BI,*h=BI+HN*GS;
  if(PS){lin(&b->s1,x,64,A2);lin(&b->s2,A2,1,h);}else{for(int j=0;j<D;j++){float m=0;for(int s=0;s<64;s++)m+=x[s*D+j];A2[j]=m/64;}lin(&b->s2,A2,1,h);}
  gelu(h,GI);ln(h,GI,b->g1,b->b1);lin(&b->s3,h,1,g);gelu(g,HN*GS);ln(g,HN*GS,b->g2,b->b2);
  lin(&b->qkv,x,64,A1);float sq=1.f/__builtin_sqrtf(HD);
  for(int hd=0;hd<HN;hd++){const float*gg=g+hd*GS;
   for(int i=0;i<64;i++){float*row=T;const float*q=A1+i*3*D+hd*HD;
    for(int j=0;j<64;j++){const float*k=A1+j*3*D+D+hd*HD,*w=shared+(i*64+j)*GS;V a=sp(0),c=sp(0);for(int t=0;t<HD;t+=4)a=wasm_f32x4_add(a,wasm_f32x4_mul(wasm_v128_load(q+t),wasm_v128_load(k+t)));for(int t=0;t<GS;t+=4)c=wasm_f32x4_add(c,wasm_f32x4_mul(wasm_v128_load(gg+t),wasm_v128_load(w+t)));
     a=wasm_f32x4_add(wasm_f32x4_mul(a,sp(sq)),c);row[j]=wasm_f32x4_extract_lane(a,0)+wasm_f32x4_extract_lane(a,1)+wasm_f32x4_extract_lane(a,2)+wasm_f32x4_extract_lane(a,3);}
    float m=row[0];for(int j=1;j<64;j++)if(row[j]>m)m=row[j];V S=sp(0);for(int j=0;j<64;j+=4){V e=vexp(wasm_f32x4_sub(wasm_v128_load(row+j),sp(m)));wasm_v128_store(row+j,e);S=wasm_f32x4_add(S,e);}
    float z=1.f/(wasm_f32x4_extract_lane(S,0)+wasm_f32x4_extract_lane(S,1)+wasm_f32x4_extract_lane(S,2)+wasm_f32x4_extract_lane(S,3));
    float*o=A2+i*D+hd*HD;for(int t=0;t<HD;t+=4)wasm_v128_store(o+t,sp(0));
    for(int j=0;j<64;j++){V p=sp(row[j]*z);const float*v=A1+j*3*D+2*D+hd*HD;for(int t=0;t<HD;t+=4)wasm_v128_store(o+t,wasm_f32x4_add(wasm_v128_load(o+t),wasm_f32x4_mul(p,wasm_v128_load(v+t))));}}}
  lin(&b->out,A2,64,A3);for(int i=0;i<64*D;i+=4)wasm_v128_store(x+i,wasm_f32x4_add(wasm_v128_load(x+i),wasm_v128_load(A3+i)));rms(x,D,b->n1);
  lin(&b->f1,x,64,A2);gelu(A2,64*2*D);lin(&b->f2,A2,64,A3);for(int i=0;i<64*D;i+=4)wasm_v128_store(x+i,wasm_f32x4_add(wasm_v128_load(x+i),wasm_v128_load(A3+i)));rms(x,D,b->n2);}
 for(int s=0;s<64;s++)ln(x+s*D,D,lg,lb);
 lin(&sqf,x,64,A2);lin(&sqt,x,64,A3);float r=__builtin_sqrtf(D);
 for(int i=0;i<64;i++)for(int j=0;j<64;j++){V a=sp(0);const float*p=A2+i*D,*q=A3+j*D;for(int t=0;t<D;t+=4)a=wasm_f32x4_add(a,wasm_f32x4_mul(wasm_v128_load(p+t),wasm_v128_load(q+t)));SC[i*64+j]=(wasm_f32x4_extract_lane(a,0)+wasm_f32x4_extract_lane(a,1)+wasm_f32x4_extract_lane(a,2)+wasm_f32x4_extract_lane(a,3))/r;}
 lin(&promo,A3+56*D,8,A2);for(int f=0;f<8;f++)for(int t=0;t<8;t++)for(int k=0;k<4;k++)SC[4096+(f*8+t)*4+k]=SC[(48+f)*64+56+t]+A2[t*8+k]*r;}
