// Leela BT4 shape (1024 wide, 15 layers) for WebAssembly SIMD, one position at a time.
// Weights stay packed (4, 5, 6 or 8 bits each) in panels of 8 outputs; each panel is unpacked once and used for all 64 squares.
#include <wasm_simd128.h>
#include <stdint.h>
#include <stddef.h>
typedef v128_t V;
#define EXP(n) __attribute__((export_name(n)))
extern unsigned char __heap_base;
static uintptr_t top=0;
void*memset(void*d,int c,size_t n){char*p=d;while(n--)*p++=c;return d;}
void*memcpy(void*d,const void*s,size_t n){char*p=d;const char*q=s;while(n--)*p++=*q++;return d;}
EXP("alloc") void* alloc(int n){if(!top)top=((uintptr_t)&__heap_base+63)&~63u;uintptr_t p=top;top=(top+n+63)&~63u;int need=(int)((top+65535)>>16)-__builtin_wasm_memory_size(0);if(need>0&&__builtin_wasm_memory_grow(0,need)==(size_t)-1){top=p;return 0;}return(void*)p;}
static inline V sp(float x){return wasm_f32x4_splat(x);}
#define LD wasm_v128_load
#define ST wasm_v128_store
#define ADD wasm_f32x4_add
#define MUL wasm_f32x4_mul
#ifdef __wasm_relaxed_simd__
#define FMA(a,b,c) wasm_f32x4_relaxed_madd(a,b,c)
#else
#define FMA(a,b,c) ADD(MUL(a,b),c)
#endif
static inline float hsum(V s){return wasm_f32x4_extract_lane(s,0)+wasm_f32x4_extract_lane(s,1)+wasm_f32x4_extract_lane(s,2)+wasm_f32x4_extract_lane(s,3);}
static inline V vexp(V x){
 x=wasm_f32x4_max(wasm_f32x4_min(x,sp(88.f)),sp(-87.f));V n=wasm_f32x4_nearest(MUL(x,sp(1.44269504088896f)));
 x=wasm_f32x4_sub(wasm_f32x4_sub(x,MUL(n,sp(0.693359375f))),MUL(n,sp(-2.12194440e-4f)));V y=sp(1.9875691500e-4f);
#define HO(c) y=ADD(MUL(y,x),sp(c));
 HO(1.3981999507e-3f)HO(8.3334519073e-3f)HO(4.1665795894e-2f)HO(1.6666665459e-1f)HO(5.0000001201e-1f)HO(1.f)HO(1.f)
 return MUL(y,(V)wasm_i32x4_shl(wasm_i32x4_add(wasm_i32x4_trunc_sat_f32x4(n),wasm_i32x4_splat(127)),23));}
#define EACH(name,expr) static void name(float*x,int n){for(int i=0;i<n;i+=4){V a=LD(x+i);ST(x+i,expr);}}
static inline V vmish(V a){V e=vexp(wasm_f32x4_min(a,sp(20.f))),w=MUL(e,ADD(e,sp(2.f)));return MUL(a,wasm_f32x4_div(w,ADD(w,sp(2.f))));}
EACH(mish,vmish(a))
EACH(silu,wasm_f32x4_div(a,ADD(sp(1.f),vexp(wasm_f32x4_neg(a)))))
#define G 64
typedef struct{int o,k,bits;const uint8_t*gs,*c;const float*s,*b;}Lin;
static float PB[8*2112] __attribute__((aligned(16)));
static int8_t LV4[16] __attribute__((aligned(16))),LV5[32] __attribute__((aligned(16))),LV6[64] __attribute__((aligned(16)));
EXP("levels") int8_t* levels(int b){return b==4?LV4:b==5?LV5:LV6;}
static inline void put(V q,V s0,V s1,float*o){V a=wasm_i16x8_extend_low_i8x16(q),b=wasm_i16x8_extend_high_i8x16(q);
 ST(o,MUL(wasm_f32x4_convert_i32x4(wasm_i32x4_extend_low_i16x8(a)),s0));ST(o+4,MUL(wasm_f32x4_convert_i32x4(wasm_i32x4_extend_high_i16x8(a)),s1));
 ST(o+8,MUL(wasm_f32x4_convert_i32x4(wasm_i32x4_extend_low_i16x8(b)),s0));ST(o+12,MUL(wasm_f32x4_convert_i32x4(wasm_i32x4_extend_high_i16x8(b)),s1));}
static inline V look(V c,const int8_t*T,int n){V r=wasm_i8x16_swizzle(LD(T),c);for(int i=1;i<n;i++)r=wasm_v128_or(r,wasm_i8x16_swizzle(LD(T+16*i),wasm_i8x16_sub(c,wasm_i8x16_splat(16*i))));return r;}
static inline V bitsof(uint8_t a,uint8_t b,int v){const V m=wasm_i8x16_const(1,2,4,8,16,32,64,-128,1,2,4,8,16,32,64,-128);V x=wasm_i8x16_shuffle(wasm_i8x16_splat((int8_t)a),wasm_i8x16_splat((int8_t)b),0,0,0,0,0,0,0,0,16,16,16,16,16,16,16,16);return wasm_v128_and(wasm_i8x16_eq(wasm_v128_and(x,m),m),wasm_i8x16_splat(v));}
static void panel(const Lin*L,int p){int K=L->k,g=0;const uint8_t*gs=L->gs+(size_t)p*((K+G-1)/G);const int b=L->bits;const V r0=LD(L->s+p),r1=LD(L->s+p+4),f=wasm_i8x16_splat(15);
 const uint8_t*c=L->c+(size_t)p*K*b/8,*x=c+4*K;
 for(int k=0;k<K;k+=G,gs+=8){V u=wasm_u16x8_load8x8(gs),s0=MUL(r0,wasm_f32x4_convert_i32x4(wasm_u32x4_extend_low_u16x8(u))),s1=MUL(r1,wasm_f32x4_convert_i32x4(wasm_u32x4_extend_high_u16x8(u)));int e=k+G<K?k+G:K;
  if(b==8){for(int i=k;i<e;i+=2)put(LD(c+8*i),s0,s1,PB+8*i);continue;}
  for(int i=k;i<e;i+=4){V v=LD(c+4*i),lo=wasm_v128_and(v,f),hi=wasm_u8x16_shr(v,4),a=wasm_i8x16_shuffle(lo,hi,0,16,1,17,2,18,3,19,4,20,5,21,6,22,7,23),d=wasm_i8x16_shuffle(lo,hi,8,24,9,25,10,26,11,27,12,28,13,29,14,30,15,31);
   if(b==4){a=look(a,LV4,1);d=look(d,LV4,1);}
   else if(b==5){a=look(wasm_v128_or(a,bitsof(x[i],x[i+1],16)),LV5,2);d=look(wasm_v128_or(d,bitsof(x[i+2],x[i+3],16)),LV5,2);}
   else{const uint8_t*y=x+K;a=look(wasm_v128_or(a,wasm_v128_or(bitsof(x[i],x[i+1],16),bitsof(y[i],y[i+1],32))),LV6,4);d=look(wasm_v128_or(d,wasm_v128_or(bitsof(x[i+2],x[i+3],16),bitsof(y[i+2],y[i+3],32))),LV6,4);}
   put(a,s0,s1,PB+8*i);put(d,s0,s1,PB+8*i+16);}}}
static void lin(const Lin*L,const float*X,int n,float*Y){int K=L->k,O=L->o;const V z=sp(0);
 for(int p=0;p<O;p+=8){panel(L,p);const V b0=L->b?LD(L->b+p):z,b1=L->b?LD(L->b+p+4):z;int r=0;
#define ROW(i) V a##i=b0,c##i=b1;const float*x##i=X+(size_t)(r+i)*K;
#define MAC(i) s=wasm_v128_load32_splat(x##i+k);a##i=FMA(s,u,a##i);c##i=FMA(s,v,c##i);
#define OUT(i) ST(Y+(size_t)(r+i)*O+p,a##i);ST(Y+(size_t)(r+i)*O+p+4,c##i);
  for(;r+6<=n;r+=6){ROW(0)ROW(1)ROW(2)ROW(3)ROW(4)ROW(5)const float*w=PB;for(int k=0;k<K;k++,w+=8){V u=LD(w),v=LD(w+4),s;MAC(0)MAC(1)MAC(2)MAC(3)MAC(4)MAC(5)}OUT(0)OUT(1)OUT(2)OUT(3)OUT(4)OUT(5)}
  for(;r+4<=n;r+=4){ROW(0)ROW(1)ROW(2)ROW(3)const float*w=PB;for(int k=0;k<K;k++,w+=8){V u=LD(w),v=LD(w+4),s;MAC(0)MAC(1)MAC(2)MAC(3)}OUT(0)OUT(1)OUT(2)OUT(3)}
  for(;r<n;r++){ROW(0)const float*w=PB;for(int k=0;k<K;k++,w+=8){V u=LD(w),v=LD(w+4),s;MAC(0)}OUT(0)}}}
static void addto(float*x,const float*y,int n,float k){V a=sp(k);for(int i=0;i<n;i+=4)ST(x+i,FMA(a,LD(y+i),LD(x+i)));}
static void norm(float*x,int n,const float*g,const float*b){V m=sp(0);for(int i=0;i<n;i+=4)m=ADD(m,LD(x+i));V mu=sp(hsum(m)/n),v=sp(0);for(int i=0;i<n;i+=4){V a=wasm_f32x4_sub(LD(x+i),mu);v=ADD(v,MUL(a,a));}V s=sp(1.f/__builtin_sqrtf(hsum(v)/n+1e-3f));for(int i=0;i<n;i+=4)ST(x+i,ADD(MUL(MUL(wasm_f32x4_sub(LD(x+i),mu),s),LD(g+i)),LD(b+i)));}
static inline float dot(const float*a,const float*b,int n){V s=sp(0);for(int i=0;i<n;i+=4)s=FMA(LD(a+i),LD(b+i),s);return hsum(s);}
static void head(const float*q,const float*k,const float*v,int st,int hd,float sq,const float*bias,float*out,int ost){float row[64] __attribute__((aligned(16)));
 for(int i=0;i<64;i++){float m=-1e30f;for(int j=0;j<64;j++){row[j]=dot(q+i*st,k+j*st,hd)*sq+bias[i*64+j];if(row[j]>m)m=row[j];}
  V S=sp(0);for(int j=0;j<64;j+=4){V e=vexp(wasm_f32x4_sub(LD(row+j),sp(m)));ST(row+j,e);S=ADD(S,e);}float z=1.f/hsum(S);float*o=out+i*ost;for(int c=0;c<hd;c+=4)ST(o+c,sp(0));
  for(int j=0;j<64;j++)addto(o,v+j*st,hd,row[j]*z);}}
static const uint8_t*qp;static const float*fp;static const int32_t*bp;static int ok;
static float*tmp(int n){float*p=alloc(n*4+16);if(!p)ok=0;return p;}
static const float*rv(int n){const float*p=fp;fp+=n;return p;}
static Lin rl(int o,int k,int bias){Lin L;int O=(o+7)&~7,g=(k+G-1)/G;L.o=O;L.k=k;L.bits=*bp++;L.gs=qp;qp+=(size_t)O*g;L.c=qp;qp+=(size_t)O*k*L.bits/8;L.s=rv(O);L.b=bias?rv(O):0;return L;}
#define D 1024
#define H 32
#define FF 1536
#define NL 15
typedef struct{Lin c,d1,d2,qkv,out,f1,f2;const float*g1,*b1,*g2,*b2,*n1,*m1,*n2,*m2;}LB;static LB lb[NL];
static Lin pre,emb,e1,e2,W,P,Q,KK,PR;static const float*mg,*ag,*eg,*eb,*eg2,*eb2;static float*SC,*T1,*T2,*T3,*GN,*BI,*X;
EXP("scores") float* scores(void){return SC;}
EXP("qend") const void* qend(void){return qp;}
EXP("fend") const void* fend(void){return fp;}
// file: int32 floats, bytes, matrices, 0 | int32 bits per matrix, padded to 16 bytes | floats | packed weights
EXP("init_big") int init_big(const int32_t*h){bp=h+4;int nm=h[2];fp=(const float*)(h+4+((nm+3)&~3));qp=(const uint8_t*)(fp+h[0]);ok=1;
 pre=rl(64*512,768,1);emb=rl(D,624,1);eg=rv(D);eb=rv(D);mg=rv(64*D);ag=rv(64*D);e1=rl(FF,D,1);e2=rl(D,FF,1);eg2=rv(D);eb2=rv(D);W=rl(4096,256,0);
 for(int i=0;i<NL;i++){LB*b=lb+i;b->c=rl(32,D,0);b->d1=rl(256,2048,1);b->g1=rv(256);b->b1=rv(256);b->d2=rl(H*256,256,1);b->g2=rv(H*256);b->b2=rv(H*256);b->qkv=rl(3*D,D,1);b->out=rl(D,D,1);b->f1=rl(FF,D,1);b->f2=rl(D,FF,1);b->n1=rv(D);b->m1=rv(D);b->n2=rv(D);b->m2=rv(D);}
 P=rl(D,D,1);Q=rl(D,D,1);KK=rl(D,D,1);PR=rl(4,D,0);
 SC=tmp(4352);T1=tmp(64*3*D);T2=tmp(64*FF);T3=tmp(64*FF);GN=tmp(H*256);BI=tmp(H*4096);X=tmp(64*D);return ok;}
static void enc(int l){float*x=X;const float al=0.42728700639623407f;LB*b=lb+l;
 lin(&b->c,x,64,T2);lin(&b->d1,T2,1,T3);silu(T3,256);norm(T3,256,b->g1,b->b1);lin(&b->d2,T3,1,GN);silu(GN,H*256);norm(GN,H*256,b->g2,b->b2);lin(&W,GN,H,BI);
 lin(&b->qkv,x,64,T1);for(int h=0;h<H;h++)head(T1+h*32,T1+D+h*32,T1+2*D+h*32,3*D,32,0.17677669529663687f,BI+h*4096,T2+h*32,D);
 lin(&b->out,T2,64,T3);addto(x,T3,64*D,al);for(int s=0;s<64;s++)norm(x+s*D,D,b->n1,b->m1);lin(&b->f1,x,64,T1);mish(T1,64*FF);lin(&b->f2,T1,64,T3);addto(x,T3,64*D,al);for(int s=0;s<64;s++)norm(x+s*D,D,b->n2,b->m2);}
static void start(const uint8_t*pl){const float al=0.42728700639623407f;
 for(int s=0;s<64;s++)for(int p=0;p<12;p++)T3[s*12+p]=pl[p*64+s];lin(&pre,T3,1,T1);
 for(int s=0;s<64;s++){float*t=T2+s*624;for(int p=0;p<112;p++)t[p]=pl[p*64+s];memcpy(t+112,T1+s*512,2048);}
 lin(&emb,T2,64,X);mish(X,64*D);for(int s=0;s<64;s++)norm(X+s*D,D,eg,eb);for(int i=0;i<64*D;i+=4)ST(X+i,ADD(MUL(LD(X+i),LD(mg+i)),LD(ag+i)));
 lin(&e1,X,64,T1);mish(T1,64*FF);lin(&e2,T1,64,T3);addto(X,T3,64*D,al);for(int s=0;s<64;s++)norm(X+s*D,D,eg2,eb2);}
static void end(const uint8_t*pl){lin(&P,X,64,T1);mish(T1,64*D);lin(&Q,T1,64,T2);lin(&KK,T1,64,T3);for(int i=0;i<64;i++)for(int j=0;j<64;j++)SC[i*64+j]=dot(T2+i*D,T3+j*D,D)*(1.f/32);lin(&PR,T3+56*D,8,T1);
 for(int f=0;f<8;f++)for(int j=0;j<8;j++){float base=SC[(48+f)*64+56+j];for(int k=0;k<3;k++)SC[4096+(f*8+j)*4+k]=base+T1[j*8+k]+T1[j*8+3];SC[4096+(f*8+j)*4+3]=base;}
 if(pl[5*64+4]){SC[4*64+6]=SC[4*64+7];SC[4*64+2]=SC[4*64];}} // castling is coded king-takes-rook
EXP("run_big") void run_big(const uint8_t*pl){start(pl);for(int l=0;l<NL;l++)enc(l);end(pl);}
