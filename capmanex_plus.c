
// capmanex_plus.c : perluasan capmanex_core.c (bentuk dukungan, kas bersama, pertumbuhan konsumsi, dampak keluarga)
// Dengan q[22..31] bawaan, hasilnya identik dengan capmanex_core.c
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
// 22 bulan akhir kopembiayaan 23 bulan akhir penjaminan 24 petir serentak satu wilayah (1/0) 25 pertumbuhan/th 26 batas pertumbuhan
// 27 kapasitas ikut ditambah saat ganti (1/0) 28 tarif pemakaian (1/0) 29 porsi aus akibat siklus
// 30 plafon bantuan pengisi kekurangan, bagian dari harga komponen (1 = penjaminan penuh)
// 31 syarat kepatuhan bulan berjalan untuk bantuan (0 = tanpa syarat)
// jejak (boleh NULL, hanya untuk desa=1): tiap akhir tahun [n][T/12][2+M] = saldo kas, layanan, usia tiap unit (bulan; -1 rusak belum diganti)
// gelap5: bulan padam (layanan <50%) pada 60 bulan pertama
void simc(const double*q,long n,int K,int T,uint64_t seed,double*truin,double*serv,double*luar,double*gelap5,float*jejak){
 int mb=q[18],me=q[19],M=mb+me,W=q[17],tg=q[14];
 double *pf[2];double g=tgamma(1+1/q[8]);double eD=2/pow(-log(1-q[6]),1/q[7]);
 for(int j=0;j<2;j++){pf[j]=malloc((T+2)*8);double eA=q[4+j]/g;
  for(int a=0;a<=T;a++){double x=a/12.0,y=(a+1)/12.0;double h=pow(y/eD,q[7])-pow(x/eD,q[7])+pow(y/eA,q[8])-pow(x/eA,q[8]);pf[j][a]=-expm1(-h);}}
 double c[2]={q[2]/mb,q[3]/me};
 int L=K*M;int*age=malloc(L*4);double*cap=malloc(L*8),*aw=malloc(L*8);int G=q[25]>0;double eAb=q[4]/g;char*up=malloc(L),*buy=malloc(L),*fr=malloc(L);int*cnt=malloc(K*4);double*s=malloc(K*8),*kk=malloc(K*8);
 for(long i=0;i<n;i++){R r;uint64_t z=seed*1000003ULL+i;for(int j=0;j<4;j++)r.s[j]=sm(&z);
  memset(age,0,L*4);memset(up,1,L);memset(buy,0,L);memset(fr,0,L);memset(cnt,0,K*4);for(int j=0;j<L;j++){cap[j]=1;aw[j]=0;}for(int v=0;v<K;v++)gelap5[i*K+v]=0;double U=q[15]*K,ex=0;
  for(int v=0;v<K;v++){truin[i*K+v]=1e9;serv[i*K+v]=0;}
  for(int t=0;t<T;t++){double add=0;double dm=G?fmin(pow(1+q[25],t/12.0),q[26]):1;double pw=(q[24]>0&&q[20]>0)?U01(&r):1;double ph=t<q[22]?q[16]:0;double hh[2]={c[0]*(1-ph)*(q[27]>0?dm:1),c[1]*(1-ph)*(q[27]>0?dm:1)},cc[2]={c[0]*(q[27]>0?dm:1),c[1]*(q[27]>0?dm:1)};
   for(int v=0;v<K;v++){int o=v*M,nb=0,ne=0;int pet=q[24]>0?pw<q[20]/12:(q[20]>0&&U01(&r)<q[20]/12);double cb=1;if(G){cb=0;for(int j=0;j<mb;j++)cb+=cap[o+j];cb/=mb;}double ld=G?fmin(dm/cb,1.25):1,wr=1-q[29]+q[29]*ld;
    for(int j=0;j<M;j++){int l=o+j,b=j>=mb;if(buy[l]){age[l]=0;up[l]=1;buy[l]=0;aw[l]=0;if(q[27]>0)cap[l]=dm;}
     double pp=pf[b][age[l]];if(G&&!b&&up[l]){double x=aw[l]/12,y=(aw[l]+wr)/12;pp=-expm1(-(pow(y/eD,q[7])-pow(x/eD,q[7])+pow(y/eAb,q[8])-pow(x/eAb,q[8])));}aw[l]+=wr;
     if(up[l]){if(U01(&r)<pp||(pet&&b)){up[l]=0;fr[l]=age[l]<W;}}
     age[l]++;if(up[l]){if(b)ne++;else nb++;}else if(fr[l])buy[l]=1;}
    double sb=(double)nb/mb,se=(double)ne/me;s[v]=sb<se?sb:se;serv[i*K+v]+=s[v]/T;if(t<60&&s[v]<0.5-1e-12)gelap5[i*K+v]+=1;
    double k=q[21]>0?q[9]*(q[10]+(1-q[10])*s[v]):q[9];kk[v]=k;double net=q[0]*q[1]*k*(q[28]>0?fmin(dm,cb*1.25):1)-q[11];add+=net>0?net*(1-q[12]):net;}
   U+=add;if(U<0)U=0;
   for(int w=0;w<K;w++){int v=(w+t)%K,o=v*M;
    for(int b=1;b>=0;b--){int a=b?mb:0,e=b?M:mb;for(int j=a;j<e;j++){int l=o+j;if(!up[l]&&!buy[l]&&(U>=hh[b]-1e-6||(t<q[23]&&kk[v]>=q[31]-1e-12&&U>=hh[b]*(1-q[30])-1e-6))){double pay=U>=hh[b]-1e-6?hh[b]:U;U-=pay;ex+=cc[b]-pay;buy[l]=1;}}}
    int un=0;for(int j=0;j<M;j++)if(!up[o+j]&&!buy[o+j])un=1;
    if(s[v]<q[13]-1e-12&&un){if(++cnt[v]>=tg&&truin[i*K+v]>1e8)truin[i*K+v]=(t+1)/12.0;}else cnt[v]=0;}
   if(jejak&&K==1&&(t+1)%12==0){float*J=jejak+(i*(T/12)+t/12)*(2+M);J[0]=U;J[1]=s[0];for(int j=0;j<M;j++)J[2+j]=(up[j]||buy[j])?(buy[j]?0:age[j]):-1;}
  }
  luar[i]=ex/T/(q[1]*K);}
 free(age);free(cap);free(aw);free(up);free(buy);free(fr);free(cnt);free(s);free(kk);free(pf[0]);free(pf[1]);}
