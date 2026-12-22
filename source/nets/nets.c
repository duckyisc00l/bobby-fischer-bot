// Maia-3 (Chessformer) and Leela T1-256x10 for WebAssembly SIMD, one position at a time.
// Weights stay in 8 bits, already laid out in panels of 8 outputs, and are used straight from the downloaded file.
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
#define LD wasm_v128_load
#define ST wasm_v128_store
#define ADD wasm_f32x4_add
#define MUL wasm_f32x4_mul
static inline float hsum(V s){return wasm_f32x4_extract_lane(s,0)+wasm_f32x4_extract_lane(s,1)+wasm_f32x4_extract_lane(s,2)+wasm_f32x4_extract_lane(s,3);}
static inline V vexp(V x){
 x=wasm_f32x4_max(wasm_f32x4_min(x,sp(88.f)),sp(-87.f));V n=wasm_f32x4_nearest(MUL(x,sp(1.44269504088896f)));
 x=wasm_f32x4_sub(wasm_f32x4_sub(x,MUL(n,sp(0.693359375f))),MUL(n,sp(-2.12194440e-4f)));V y=sp(1.9875691500e-4f);
#define HO(c) y=ADD(MUL(y,x),sp(c));
 HO(1.3981999507e-3f)HO(8.3334519073e-3f)HO(4.1665795894e-2f)HO(1.6666665459e-1f)HO(5.0000001201e-1f)HO(1.f)HO(1.f)
 return MUL(y,(V)wasm_i32x4_shl(wasm_i32x4_add(wasm_i32x4_trunc_sat_f32x4(n),wasm_i32x4_splat(127)),23));}
static inline V vgelu(V x){V z=MUL(x,sp(0.70710678118f)),a=wasm_f32x4_abs(z),t=wasm_f32x4_div(sp(1.f),ADD(sp(1.f),MUL(a,sp(0.3275911f)))),y=sp(1.061405429f);
#define GO(c) y=ADD(MUL(y,t),sp(c));
 GO(-1.453152027f)GO(1.421413741f)GO(-0.284496736f)GO(0.254829592f)
 y=MUL(MUL(y,t),vexp(wasm_f32x4_neg(MUL(a,a))));V e=wasm_f32x4_sub(sp(1.f),y);e=wasm_v128_or(e,wasm_v128_and(z,wasm_i32x4_splat(0x80000000)));return MUL(MUL(x,sp(.5f)),ADD(sp(1.f),e));}
#define EACH(name,expr) static void name(float*x,int n){for(int i=0;i<n;i+=4){V a=LD(x+i);ST(x+i,expr);}}
EACH(gelu,vgelu(a))
static inline V vmish(V a){V e=vexp(wasm_f32x4_min(a,sp(20.f))),w=MUL(e,ADD(e,sp(2.f)));return MUL(a,wasm_f32x4_div(w,ADD(w,sp(2.f))));}
EACH(mish,vmish(a))
EACH(silu,wasm_f32x4_div(a,ADD(sp(1.f),vexp(wasm_f32x4_neg(a)))))
static inline V vr2(V a){a=wasm_f32x4_max(a,sp(0.f));return MUL(a,a);}
EACH(relu2,vr2(a))
typedef struct{int o,k;const int8_t*w;float*s,*b;}Lin;
static void lin(const Lin*L,const float*X,int n,float*Y){
 int K=L->k,O=L->o;const V z=sp(0);
 for(int p=0;p<O;p+=8){const int8_t*W=L->w+(size_t)p*K;V s0=LD(L->s+p),s1=LD(L->s+p+4),b0=L->b?LD(L->b+p):z,b1=L->b?LD(L->b+p+4):z;int r=0;
#define W8 V q=wasm_i16x8_load8x8(w),u=wasm_f32x4_convert_i32x4(wasm_i32x4_extend_low_i16x8(q)),v=wasm_f32x4_convert_i32x4(wasm_i32x4_extend_high_i16x8(q)),s;
  for(;r+4<=n;r+=4){const float*x0=X+r*K,*x1=x0+K,*x2=x1+K,*x3=x2+K;V a0=z,a1=z,c0=z,c1=z,d0=z,d1=z,e0=z,e1=z;const int8_t*w=W;
   for(int k=0;k<K;k++,w+=8){W8
    s=wasm_v128_load32_splat(x0+k);a0=ADD(a0,MUL(s,u));a1=ADD(a1,MUL(s,v));s=wasm_v128_load32_splat(x1+k);c0=ADD(c0,MUL(s,u));c1=ADD(c1,MUL(s,v));
    s=wasm_v128_load32_splat(x2+k);d0=ADD(d0,MUL(s,u));d1=ADD(d1,MUL(s,v));s=wasm_v128_load32_splat(x3+k);e0=ADD(e0,MUL(s,u));e1=ADD(e1,MUL(s,v));}
   float*y=Y+r*O+p;ST(y,ADD(MUL(a0,s0),b0));ST(y+4,ADD(MUL(a1,s1),b1));y+=O;ST(y,ADD(MUL(c0,s0),b0));ST(y+4,ADD(MUL(c1,s1),b1));y+=O;ST(y,ADD(MUL(d0,s0),b0));ST(y+4,ADD(MUL(d1,s1),b1));y+=O;ST(y,ADD(MUL(e0,s0),b0));ST(y+4,ADD(MUL(e1,s1),b1));}
  for(;r<n;r++){const float*x=X+r*K;const int8_t*w=W;V a0=z,a1=z;for(int k=0;k<K;k++,w+=8){W8 s=wasm_v128_load32_splat(x+k);a0=ADD(a0,MUL(s,u));a1=ADD(a1,MUL(s,v));}ST(Y+r*O+p,ADD(MUL(a0,s0),b0));ST(Y+r*O+p+4,ADD(MUL(a1,s1),b1));}}}
static void addto(float*x,const float*y,int n,float k){V a=sp(k);for(int i=0;i<n;i+=4)ST(x+i,ADD(LD(x+i),MUL(a,LD(y+i))));}
static void rms(float*x,int D,const float*g){for(int r=0;r<64;r++,x+=D){V v=sp(0);for(int i=0;i<D;i+=4){V a=LD(x+i);v=ADD(v,MUL(a,a));}V s=sp(1.f/__builtin_sqrtf(hsum(v)/D+1.1920929e-07f));for(int i=0;i<D;i+=4)ST(x+i,MUL(MUL(LD(x+i),s),LD(g+i)));}}
static void norm(float*x,int n,const float*g,const float*b,float eps){V m=sp(0);for(int i=0;i<n;i+=4)m=ADD(m,LD(x+i));V mu=sp(hsum(m)/n),v=sp(0);for(int i=0;i<n;i+=4){V a=wasm_f32x4_sub(LD(x+i),mu);v=ADD(v,MUL(a,a));}V s=sp(1.f/__builtin_sqrtf(hsum(v)/n+eps));for(int i=0;i<n;i+=4)ST(x+i,ADD(MUL(MUL(wasm_f32x4_sub(LD(x+i),mu),s),LD(g+i)),LD(b+i)));}
static inline float dot(const float*a,const float*b,int n){V s=sp(0);for(int i=0;i<n;i+=4)s=ADD(s,MUL(LD(a+i),LD(b+i)));return hsum(s);}
// one attention head: q,k,v are rows of 'st' floats; bias is 64x64; writes hd floats per square
static void head(const float*q,const float*k,const float*v,int st,int hd,float sq,const float*bias,float*out,int ost,float*row){
 for(int i=0;i<64;i++){float m=-1e30f;for(int j=0;j<64;j++){row[j]=dot(q+i*st,k+j*st,hd)*sq+bias[i*64+j];if(row[j]>m)m=row[j];}
  V S=sp(0);for(int j=0;j<64;j+=4){V e=vexp(wasm_f32x4_sub(LD(row+j),sp(m)));ST(row+j,e);S=ADD(S,e);}float z=1.f/hsum(S);float*o=out+i*ost;for(int c=0;c<hd;c+=4)ST(o+c,sp(0));
  for(int j=0;j<64;j++)addto(o,v+j*st,hd,row[j]*z);}}
static const int8_t*qp;static float*fp;static int ok;
static float*tmp(int n){float*p=alloc(n*4+16);if(!p)ok=0;return p;}
static Lin rl(int o,int k,int bias){Lin L;int O=(o+7)&~7;L.o=O;L.k=k;L.w=qp;qp+=(size_t)O*k;L.s=fp;fp+=O;L.b=0;if(bias){L.b=fp;fp+=O;}return L;}
static float*rv(int n){float*p=fp;fp+=n;return p;}
static float*SC,*T1,*T2,*T3,*GN,*BI;
EXP("scores") float* scores(void){return SC;}
EXP("fend") const void* fend(void){return fp;}
EXP("qend") const void* qend(void){return qp;}
EXP("room") int room(void){ok=1;SC=tmp(4352);T1=tmp(64*1536);T2=tmp(64*1024);T3=tmp(64*1024);GN=tmp(4096);BI=tmp(16*4096);return ok;}
// ---- Maia-3 23M ----
#define MD 512
#define MH 16
#define MG 128
typedef struct{Lin qkv,out,s1,s2,s3,f1,f2;float*g1,*b1,*g2,*b2,*n1,*n2;}MB;static MB mb[8];static float*lo,*hi,*lg,*lb,*mx;static Lin sh,tk,sf,st,pr;
EXP("init_maia") int init_maia(const int8_t*q,float*f){qp=q;fp=f;ok=1;lo=rv(128);hi=rv(128);sh=rl(4096,MG,0);tk=rl(MD,352,1);
 for(int i=0;i<8;i++){MB*b=mb+i;b->qkv=rl(3*MD,MD,0);b->out=rl(MD,MD,0);b->s1=rl(32,MD,1);b->s2=rl(128,2048,1);b->g1=rv(128);b->b1=rv(128);b->s3=rl(MH*MG,128,1);b->g2=rv(MH*MG);b->b2=rv(MH*MG);b->f1=rl(2*MD,MD,1);b->f2=rl(MD,2*MD,1);b->n1=rv(MD);b->n2=rv(MD);}
 lg=rv(MD);lb=rv(MD);sf=rl(MD,MD,0);st=rl(MD,MD,0);pr=rl(4,MD,0);mx=tmp(64*MD);return ok;}
static void policy(const float*Q,const float*K,int D,float k){for(int i=0;i<64;i++)for(int j=0;j<64;j++)SC[i*64+j]=dot(Q+i*D,K+j*D,D)*k;}
EXP("run_maia") void run_maia(const uint8_t*tok,float elo){float*x=mx,wl=elo/5000.f,wh=1-wl;
 for(int s=0;s<64;s++){float*t=T3+s*352;for(int j=0;j<96;j++)t[j]=tok[s*96+j];for(int j=0;j<128;j++)t[96+j]=t[224+j]=wl*lo[j]+wh*hi[j];}lin(&tk,T3,64,x);
 for(int l=0;l<8;l++){MB*b=mb+l;lin(&b->s1,x,64,T2);lin(&b->s2,T2,1,T3);gelu(T3,128);norm(T3,128,b->g1,b->b1,1e-5f);lin(&b->s3,T3,1,GN);gelu(GN,MH*MG);norm(GN,MH*MG,b->g2,b->b2,1e-5f);lin(&sh,GN,MH,BI);
  lin(&b->qkv,x,64,T1);for(int h=0;h<MH;h++)head(T1+h*32,T1+MD+h*32,T1+2*MD+h*32,3*MD,32,0.17677669529663687f,BI+h*4096,T2+h*32,MD,T3);
  lin(&b->out,T2,64,T3);addto(x,T3,64*MD,1.f);rms(x,MD,b->n1);lin(&b->f1,x,64,T1);gelu(T1,64*2*MD);lin(&b->f2,T1,64,T3);addto(x,T3,64*MD,1.f);rms(x,MD,b->n2);}
 for(int s=0;s<64;s++)norm(x+s*MD,MD,lg,lb,1e-5f);lin(&sf,x,64,T2);lin(&st,x,64,T3);float r=__builtin_sqrtf(MD);policy(T2,T3,MD,1.f/r);lin(&pr,T3+56*MD,8,T1);
 for(int f=0;f<8;f++)for(int t=0;t<8;t++)for(int k=0;k<4;k++)SC[4096+(f*8+t)*4+k]=SC[(48+f)*64+56+t]+T1[t*8+k]*r;}
// ---- Leela T1-256x10 ----
#define LD_ 256
typedef struct{Lin c,d1,d2,qkv,out,f1,f2;float*g1,*b1,*g2,*b2,*n1,*m1,*n2,*m2;}LB;static LB lbk[10];static float*pos,*mg,*ag,*lx;static Lin emb,W,P,Q,K,PR;
EXP("init_leela") int init_leela(const int8_t*q,float*f){qp=q;fp=f;ok=1;pos=rv(4096);mg=rv(64*256);ag=rv(64*256);emb=rl(256,176,1);W=rl(4096,256,0);
 for(int i=0;i<10;i++){LB*b=lbk+i;b->c=rl(32,256,0);b->d1=rl(256,2048,1);b->g1=rv(256);b->b1=rv(256);b->d2=rl(2048,256,1);b->g2=rv(2048);b->b2=rv(2048);b->qkv=rl(768,256,1);b->out=rl(256,256,1);b->f1=rl(1024,256,1);b->f2=rl(256,1024,1);b->n1=rv(256);b->m1=rv(256);b->n2=rv(256);b->m2=rv(256);}
 P=rl(256,256,1);Q=rl(256,256,1);K=rl(256,256,1);PR=rl(4,256,0);lx=tmp(64*256);return ok;}
EXP("run_leela") void run_leela(const uint8_t*pl){float*x=lx;const float al=0.47287080450158789f;
 for(int s=0;s<64;s++){float*t=T3+s*176;for(int p=0;p<112;p++)t[p]=pl[p*64+s];for(int j=0;j<64;j++)t[112+j]=pos[s*64+j];}
 lin(&emb,T3,64,x);mish(x,64*256);for(int i=0;i<64*256;i+=4)ST(x+i,ADD(MUL(LD(x+i),LD(mg+i)),LD(ag+i)));
 for(int l=0;l<10;l++){LB*b=lbk+l;lin(&b->c,x,64,T2);lin(&b->d1,T2,1,T3);silu(T3,256);norm(T3,256,b->g1,b->b1,1e-3f);lin(&b->d2,T3,1,GN);silu(GN,2048);norm(GN,2048,b->g2,b->b2,1e-3f);lin(&W,GN,8,BI);
  lin(&b->qkv,x,64,T1);for(int h=0;h<8;h++)head(T1+h*32,T1+256+h*32,T1+512+h*32,768,32,0.17677669529663687f,BI+h*4096,T2+h*32,256,T3);
  lin(&b->out,T2,64,T3);addto(x,T3,64*256,al);for(int s=0;s<64;s++)norm(x+s*256,256,b->n1,b->m1,1e-6f);lin(&b->f1,x,64,T1);relu2(T1,64*1024);lin(&b->f2,T1,64,T3);addto(x,T3,64*256,al);for(int s=0;s<64;s++)norm(x+s*256,256,b->n2,b->m2,1e-6f);}
 lin(&P,x,64,T1);mish(T1,64*256);lin(&Q,T1,64,T2);lin(&K,T1,64,T3);policy(T2,T3,256,1.f/16);lin(&PR,T3+56*256,8,T1);
 for(int f=0;f<8;f++)for(int j=0;j<8;j++){float base=SC[(48+f)*64+56+j];for(int k=0;k<3;k++)SC[4096+(f*8+j)*4+k]=base+T1[j*8+k]+T1[j*8+3];SC[4096+(f*8+j)*4+3]=base;}
 if(pl[5*64+4]){SC[4*64+6]=SC[4*64+7];SC[4*64+2]=SC[4*64];}} // castling is coded king-takes-rook
