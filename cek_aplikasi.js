
// Model CapManEx: sama dengan capmanex_plus.c untuk satu desa. Dipakai di halaman dan di Web Worker.
function gammaFn(z){const g=7,c=[.99999999999980993,676.5203681218851,-1259.1392167224028,771.32342877765313,-176.61502916214059,12.507343278686905,-.13857109526572012,9.9843695780195716e-6,1.5056327351493116e-7];z-=1;let x=c[0];for(let i=1;i<9;i++)x+=c[i]/(z+i);const t=z+g+.5;return Math.sqrt(2*Math.PI)*Math.pow(t,z+.5)*Math.exp(-t)*x}
function acak(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function siap(p){const lfp=p.kimia=='lfp',f=p.batas?1:.5;const kwh=p.N*p.wh/1000/.9/(lfp?.8:.5),x=1+p.log/100;
 return{Cb:kwh*p.hb*x,Ce:p.kwp*p.he*x,Lb:(lfp?13:4)*f,Le:10*f,mb:p.modular?10:1,me:p.modular?5:1,bocor:p.lindung?.05:.3,kwh}}
const eD=2/Math.pow(-Math.log(.95),2);
function H(y,L){const e=L/gammaFn(4/3);return Math.sqrt(y/eD)+Math.pow(y/e,3)}
function simulasi(p,n,seed){const s=siap(p),{mb,me}=s,M=mb+me,T=240,r=acak(seed),c0=s.Cb/mb,c1=s.Ce/me,k0=p.k0/100,pt=p.petir/1200;
 const pf=[s.Lb,s.Le].map(L=>Float64Array.from({length:T+1},(_,a)=>1-Math.exp(H(a/12,L)-H((a+1)/12,L))));
 let run=0,lay=0,luar=0;const age=new Int32Array(M),up=new Uint8Array(M),buy=new Uint8Array(M),fr=new Uint8Array(M);
 for(let i=0;i<n;i++){age.fill(0);up.fill(1);buy.fill(0);fr.fill(0);let U=0,cnt=0,mati=false;
  for(let t=0;t<T;t++){const petir=pt>0&&r()<pt;let nb=0,ne=0;
   for(let j=0;j<M;j++){const b=j>=mb;if(buy[j]){age[j]=0;up[j]=1;buy[j]=0}
    if(up[j]&&(r()<pf[b?1:0][age[j]]||(petir&&b))){up[j]=0;fr[j]=age[j]<p.gar?1:0}
    age[j]++;if(up[j]){b?ne++:nb++}else if(fr[j])buy[j]=1}
   const sv=Math.min(nb/mb,ne/me);lay+=sv;const net=p.iuran*p.N*k0*(.3+.7*sv)-p.opex;U+=net>0?net*(1-s.bocor):net;if(U<0)U=0;
   for(let q=0;q<M;q++){const j=(q+mb)%M,c=j>=mb?c1:c0;if(!up[j]&&!buy[j]&&(U>=c-1e-6||(p.bantu&&p.k0>=80&&U>=c*.25-1e-6))){const b=U>=c-1e-6?c:U;U-=b;luar+=c-b;buy[j]=1}}
   let un=false;for(let j=0;j<M;j++)if(!up[j]&&!buy[j])un=true;
   if(sv<.5-1e-12&&un){if(++cnt>=6)mati=true}else cnt=0}
  if(mati)run++}
 return{psi:100*run/n,lay:lay/n/T,bantu:luar/n,...s}}
function iuranAman(p,n){let lo=5e3,hi=3e5;if(simulasi({...p,iuran:hi},n,7).psi>10)return null;while(hi-lo>400){const m=(lo+hi)/2;simulasi({...p,iuran:m},n,7).psi<=10?hi=m:lo=m}return Math.ceil(hi/500)*500}
function rencana(p,n){const s=siap(p),r=acak(5),out=[];for(const[L,c,m]of[[s.Lb,s.Cb/s.mb,s.mb],[s.Le,s.Ce/s.me,s.me]]){const e=L/gammaFn(4/3),h=new Float64Array(20);let g=0;
  for(let i=0;i<n;i++){let t=0;for(;;){const x=Math.min(eD*Math.log(1-r())**2,e*Math.cbrt(-Math.log(1-r())));t+=Math.max(x,1/24);if(t>=20)break;x*12<p.gar?g++:h[Math.floor(t)]++}}
  out.push({unit:m,harga:c,th:Array.from(h,v=>v/n*m*c),jumlah:h.reduce((a,b)=>a+b,0)/n*m,garansi:g/n*m})}return out}
function rkk(p,q){const s=siap(p),nb=Math.min(q.rb,s.mb),ne=Math.min(q.re,s.me),F=(u,L)=>{const a=Math.max(u,p.gar/12),b=u+2;return b>a?1-Math.exp(H(a,L)-H(b,L)):0};
 const masuk=(p.iuran*p.N*q.kk/100-p.opex)*24*(1-s.bocor),keluar=s.Cb/s.mb*(nb+(s.mb-nb)*F(q.ub,s.Lb))+s.Ce/s.me*(ne+(s.me-ne)*F(q.ue,s.Le));return{ada:Math.max(0,q.saldo+masuk),keluar,r:Math.max(0,q.saldo+masuk)/keluar}}

const d={N:400,iuran:35000,wh:350,kwp:150,k0:90,opex:5e6,kimia:'lfp',gar:24,modular:true,batas:true,lindung:true,bantu:false,hb:2948160,he:2487510,log:20,petir:0};
const u=[['paket+garansi 35rb (C 3,96)',{}],['paket 35rb (C 20,3)',{gar:0}],['paket 25rb (C 99,2)',{gar:0,iuran:25000}],['garansi 30rb (C 54,1)',{iuran:30000}],['usulan 30rb (C 1,1; Rp286 jt)',{iuran:30000,bantu:true}],['usulan 35rb petir 5% (C 12,9)',{bantu:true,petir:5}],['lama 25rb (C 100; lay 8,9)',{iuran:25000,kimia:'la',hb:2026860,gar:0,modular:false,batas:false,lindung:false}]];
for(const[n,o]of u){const x=simulasi({...d,...o},100000,11);console.log(n,x.psi.toFixed(2),(100*x.lay).toFixed(1),(x.bantu/1e6).toFixed(0))}
let t=Date.now();console.log('iuran aman (C 33.900)',iuranAman(d,3000),Date.now()-t,'ms');t=Date.now();simulasi(d,12000,1);console.log(Date.now()-t,'ms');
const r=rencana(d,100000);console.log(r.map(x=>[x.jumlah.toFixed(2),x.garansi.toFixed(2),(x.jumlah*x.harga/1e6).toFixed(0)]));
console.log(rkk(d,{saldo:120e6,kk:90,ub:6,ue:6,rb:0,re:0}));