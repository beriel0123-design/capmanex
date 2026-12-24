
// capmanex_core.c : mesin cepat model CapManEx (implementasi kedua, setara capmanex_model.py)
// gcc -O3 -march=native -shared -fPIC capmanex_core.c -o libcapmanex.so -lm
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static inline uint64_t rotl(uint64_t x,int k){return (x<<k)|(x>>(64-k));}
typedef struct{uint64_t s[4];}R;
static uint64_t sm(uint64_t*x){uint64_t z=(*x+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
static inline double U01(R*r){uint64_t*s=r->s,o=rotl(s[1]*5,7)*9,t=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rotl(s[3],45);return (o>>11)*(1.0/9007199254740992.0);}
// par: 0 iuran 1 N 2 biaya bank 3 biaya elek 4 mean bat 5 mean elek 6 p_dini 7 k_dini 8 k_aus 9 k0 10 k_padam
// 11 opex 12 bocor 13 ambang 14 tunggu 15 u0/desa 16 kofin 17 garansi bln 18 mb 19 me 20 guncangan/th 21 umpan balik
void simc(const double*q,long n,int K,int T,uint64_t seed,double*truin,double*serv,double*luar){
 int mb=q[18],me=q[19],M=mb+me,W=q[17],tg=q[14];
 double *pf[2];double g=tgamma(1+1/q[8]);double eD=2/pow(-log(1-q[6]),1/q[7]);
 for(int j=0;j<2;j++){pf[j]=malloc((T+2)*8);double eA=q[4+j]/g;
  for(int a=0;a<=T;a++){double x=a/12.0,y=(a+1)/12.0;double h=pow(y/eD,q[7])-pow(x/eD,q[7])+pow(y/eA,q[8])-pow(x/eA,q[8]);pf[j][a]=-expm1(-h);}}
 double c[2]={q[2]/mb,q[3]/me},h[2]={c[0]*(1-q[16]),c[1]*(1-q[16])};
 int L=K*M;int*age=malloc(L*4);char*up=malloc(L),*buy=malloc(L),*fr=malloc(L);int*cnt=malloc(K*4);double*s=malloc(K*8);
 for(long i=0;i<n;i++){R r;uint64_t z=seed*1000003ULL+i;for(int j=0;j<4;j++)r.s[j]=sm(&z);
  memset(age,0,L*4);memset(up,1,L);memset(buy,0,L);memset(fr,0,L);memset(cnt,0,K*4);double U=q[15]*K,ex=0;
  for(int v=0;v<K;v++){truin[i*K+v]=1e9;serv[i*K+v]=0;}
  for(int t=0;t<T;t++){double add=0;
   for(int v=0;v<K;v++){int o=v*M,nb=0,ne=0;int pet=q[20]>0&&U01(&r)<q[20]/12;
    for(int j=0;j<M;j++){int l=o+j,b=j>=mb;if(buy[l]){age[l]=0;up[l]=1;buy[l]=0;}
     if(up[l]){if(U01(&r)<pf[b][age[l]]||(pet&&b)){up[l]=0;fr[l]=age[l]<W;}}
     age[l]++;if(up[l]){if(b)ne++;else nb++;}else if(fr[l])buy[l]=1;}
    double sb=(double)nb/mb,se=(double)ne/me;s[v]=sb<se?sb:se;serv[i*K+v]+=s[v]/T;
    double k=q[21]>0?q[9]*(q[10]+(1-q[10])*s[v]):q[9];double net=q[0]*q[1]*k-q[11];add+=net>0?net*(1-q[12]):net;}
   U+=add;if(U<0)U=0;
   for(int w=0;w<K;w++){int v=(w+t)%K,o=v*M;
    for(int b=1;b>=0;b--){int a=b?mb:0,e=b?M:mb;for(int j=a;j<e;j++){int l=o+j;if(!up[l]&&!buy[l]&&U>=h[b]-1e-6){U-=h[b];ex+=c[b]-h[b];buy[l]=1;}}}
    int un=0;for(int j=0;j<M;j++)if(!up[o+j]&&!buy[o+j])un=1;
    if(s[v]<q[13]-1e-12&&un){if(++cnt[v]>=tg&&truin[i*K+v]>1e8)truin[i*K+v]=(t+1)/12.0;}else cnt[v]=0;}
  }
  luar[i]=ex/T/(q[1]*K);}
 free(age);free(up);free(buy);free(fr);free(cnt);free(s);free(pf[0]);free(pf[1]);}
