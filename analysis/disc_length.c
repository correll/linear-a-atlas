/* Simulated annealing without fixed values, from a given start (used by disc_length.py). Best number of attested pairs; best map in out. */
#include <math.h>
#include <string.h>
#include <stdint.h>
static uint64_t s; static inline uint32_t r32(void){ s^=s<<13; s^=s>>7; s^=s<<17; return (uint32_t)(s>>32); }
/* Signs nfree..ns-1 keep their start value. */
int fit(int ns,int nfree,int nv,int np,const int*pa,const int*pb,const unsigned char*att,const int*start,double T0,int steps,uint64_t seed,int*out){
  static int adj[256][512]; int best=-1,m[256],inv[256],deg[256]; memset(deg,0,sizeof deg);
  for(int i=0;i<np;i++){ adj[pa[i]][deg[pa[i]]++]=i; if(pb[i]!=pa[i]) adj[pb[i]][deg[pb[i]]++]=i; }
  s=seed*2654435761ULL+88172645463325252ULL; for(int i=0;i<20;i++) r32();
  for(int v=0;v<nv;v++) inv[v]=-1; for(int i=0;i<ns;i++){m[i]=start[i];inv[m[i]]=i;}
  int cur=0; for(int i=0;i<np;i++) cur+=att[m[pa[i]]*nv+m[pb[i]]]; best=cur; memcpy(out,m,ns*sizeof(int));
  for(int t=0;t<steps;t++){ double T=T0*(1-(double)t/steps)+0.01; int a=r32()%nfree,v=r32()%nv,b=inv[v],old=m[a]; if(v==old||b>=nfree) continue; int g=0;
   #define SUM(sg) for(int k=0;k<deg[a];k++){int i=adj[a][k]; g+=sg att[m[pa[i]]*nv+m[pb[i]]];} if(b>=0) for(int k=0;k<deg[b];k++){int i=adj[b][k]; if(pa[i]==a||pb[i]==a) continue; g+=sg att[m[pa[i]]*nv+m[pb[i]]];}
   SUM(-) m[a]=v; if(b>=0) m[b]=old; SUM(+)
   if(g>=0||r32()/4294967296.0<exp(g/T)){inv[v]=a;inv[old]=b;cur+=g;if(cur>best){best=cur;memcpy(out,m,ns*sizeof(int));}} else {m[a]=old;if(b>=0)m[b]=v;} }
  return best; }
