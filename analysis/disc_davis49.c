/* Simulated annealing: give each Disc sign a distinct value so that as many distinct sign pairs as possible are attested.
   At most K of the anchored signs may leave their anchor value. Returns best number of pairs; best map in out. */
#include <math.h>
#include <string.h>
#include <stdint.h>
static uint64_t s; static inline uint32_t r32(void){ s^=s<<13; s^=s>>7; s^=s<<17; return (uint32_t)(s>>32); }
static inline double u01(void){ return r32()/4294967296.0; }
int fit(int ns,int nv,int np,const int*pa,const int*pb,const unsigned char*att,const int*anchor,int K,int steps,int restarts,uint64_t seed,int*out){
  int best=-1,m[256],inv[256],deg[256],adj[256][256]; memset(deg,0,sizeof deg);
  for(int i=0;i<np;i++){ adj[pa[i]][deg[pa[i]]++]=i; if(pb[i]!=pa[i]) adj[pb[i]][deg[pb[i]]++]=i; }
  s=seed*2654435761ULL+88172645463325252ULL; for(int i=0;i<20;i++) r32();
  for(int r=0;r<restarts;r++){
    for(int v=0;v<nv;v++) inv[v]=-1;
    for(int i=0;i<ns;i++){ m[i]=anchor[i]; if(anchor[i]>=0) inv[anchor[i]]=i; }
    for(int i=0;i<ns;i++) if(m[i]<0){ int v; do v=r32()%nv; while(inv[v]>=0); m[i]=v; inv[v]=i; }
    int cur=0,dev=0; for(int i=0;i<np;i++) cur+=att[m[pa[i]]*nv+m[pb[i]]];
    if(cur>best){best=cur;memcpy(out,m,ns*sizeof(int));}
    for(int t=0;t<steps;t++){
      double T=2.0*(1-(double)t/steps)+0.01; int a=r32()%ns, v=r32()%nv, b=inv[v], old=m[a]; if(v==old) continue;
      int d=dev; if(anchor[a]>=0) d+=(v!=anchor[a])-(old!=anchor[a]); if(b>=0&&anchor[b]>=0) d+=(old!=anchor[b])-(v!=anchor[b]);
      if(d>K) continue;
      int g=0; 
      #define SUM(sg) for(int k=0;k<deg[a];k++){int i=adj[a][k]; g+=sg att[m[pa[i]]*nv+m[pb[i]]];} \
        if(b>=0) for(int k=0;k<deg[b];k++){int i=adj[b][k]; if(pa[i]==a||pb[i]==a) continue; g+=sg att[m[pa[i]]*nv+m[pb[i]]];}
      SUM(-) m[a]=v; if(b>=0) m[b]=old; SUM(+)
      if(g>=0||u01()<exp(g/T)){ inv[v]=a; inv[old]=b; cur+=g; dev=d; if(cur>best){best=cur;memcpy(out,m,ns*sizeof(int));} }
      else { m[a]=old; if(b>=0) m[b]=v; }
    } }
  return best; }
