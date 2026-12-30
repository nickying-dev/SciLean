// Independent finite verification of IndependentEdges.tex.
// Compile with g++ -O3 -std=c++17 verify_independent_edges.cpp -o verify_independent_edges
// No arguments: all labelled graphs up to 7 vertices and explicit examples.
// Optional arguments: graph6 data files for orders 8 and 9 from
// https://users.cecs.anu.edu.au/~bdm/data/graphs.html
// Run e.g. ./verify_independent_edges graph8.g6 graph9.g6
// Uses the conflict graph on edges. Its clique number is nu, its
// chromatic number is theta, since pairwise compatible edges have
// a union of endpoints that forms a clique. No structure lemma
// from the paper is used to compute either number.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
using U=unsigned long long;
using B=__uint128_t;
int cnt(B x){return __builtin_popcountll(U(x))+__builtin_popcountll(U(x>>64));}
int low(B x){return U(x) ? __builtin_ctzll(U(x)) : 64+__builtin_ctzll(U(x>>64));}
constexpr int N=16;
struct Graph {
 int n;
 int adj[N]{};
 explicit Graph(int s):n(s){assert(s<=N);}
 void flip(int i,int j){assert(i!=j);adj[i]^=1<<j;adj[j]^=1<<i;}
 bool edge(int i,int j)const{return (adj[i]>>j)&1;}
 bool valid()const{for(int i=0;i<n;i++)if(!adj[i])return false;return true;}
 // Compute the predicted parameter of the reduced complement from its adjacency matrix.
 int reduced()const{
  set<int> unseen;
  vector<int> rep;
  for(int i=0;i<n;i++){
   int a=((1<<n)-1)^(adj[i]|(1<<i));
   if(a && unseen.insert(a).second) rep.push_back(i);
  }
  int h=rep.size(),d[N]{},big=0,x=-1;
  for(int v:rep){
    for(int u:rep)if(v!=u&&!edge(u,v))d[v]++;
    if(d[v]>1)big++;
    if(d[v]>=4)x=v;
  }
  if(h>=8&&!big)return h/2;
  if(x<0)return 0;
  int leaves=0,arms=0;
  for(int v:rep)if(v!=x&&!edge(v,x)){
   if(d[v]==1){leaves++;continue;}
   if(d[v]!=2)return 0;
   for(int u:rep)if(u!=v&&u!=x&&!edge(u,v)){
    if(d[u]!=1)return 0;
    arms++;
   }
  }
  if(arms<4||leaves>1||1+2*arms+leaves!=h)return 0;
  return arms;
 }
 int inducedMatching(int active)const{
  if(!active)return 0;
  int i=__builtin_ctz(active);
  int others=active^(1<<i);
  int opt=inducedMatching(others);
  for(int t=others&~adj[i];t;t&=t-1){
   int j=__builtin_ctz(t);
   opt=max(opt,1+inducedMatching(others&adj[i]&adj[j]));
  }
  return opt;
 }
};
struct Conflict {
 int m=0;
 B f[121]{};
 B full()const{return (B(1)<<m)-1;}
 explicit Conflict(const Graph& g){
   int e[121],co[121];
   for(int i=0;i<g.n;i++)for(int j=0;j<i;j++)if(g.edge(i,j)){
     e[m]=(1<<i)|(1<<j);
     co[m]=(g.adj[i]&g.adj[j])|e[m];
     for(int t=0;t<m;t++)if((co[t]&e[m])!=e[m]){
       f[m]|=B(1)<<t; f[t]|=B(1)<<m;
     }
     m++;
   }
 }
 bool has(B a,int k)const{
  if(!k)return true;
  while(cnt(a)>=k){
   int i=low(a);a&=a-1;
   if(has(a&f[i],k-1))return true;
  }
  return false;
 }
 B independent[10]{};
 bool colors(B a,int used,int q){
   if(!a)return true;
   int v=-1,best=-1;
   for(B t=a;t;t&=t-1){
    int i=low(t),sat=0;
    for(int c=0;c<used;c++)sat+=bool(f[i]&independent[c]);
    if(sat==q)return false;
    int priority=128*sat+cnt(a&f[i]);
    if(priority>best){best=priority;v=i;}
   }
   B bit=B(1)<<v;
   for(int c=0;c<min(used+1,q);c++)if(!(f[v]&independent[c])){
    independent[c]^=bit;
    bool ok=colors(a^bit,max(used,c+1),q);
    independent[c]^=bit;
    if(ok)return true;
   }
   return false;
 }
};
int choose(int n,int k){int x=1;for(int i=1;i<=k;i++)x=x*(n-i+1)/i;return x;}
int qval(int r){int q=4;while(choose(q-1,q/2-1)<r)q++;return q;}
struct Stats {
 long long total=0,nonisolated=0,small=0,critical=0;
 void check(const Graph& g){
  total++;
  if(!g.valid())return;
  nonisolated++;
  int r=g.reduced();
  Conflict h(g);B all=h.full();
  if(h.has(all,5)){assert(r==0);return;}
  small++;
  int nu=4;while(!h.has(all,nu))nu--;
  int theta=nu;
  while(!h.colors(all,0,theta)){theta++;assert(theta<10);}
  assert((nu==4&&theta>4)==(r>0));
  if(r){critical++;assert(theta==qval(r));}
  else assert(nu==theta);
  int im=g.inducedMatching((1<<g.n)-1);
  assert(!r || r==im);
  if(im>=2){assert(nu==4);assert(theta==qval(im));}
 }
 void print(const string& s)const{
  cout<<s<<" total="<<total<<" without isolates="<<nonisolated
      <<" nu<=4="<<small<<" nu=4<theta="<<critical<<endl;
 }
};
int main(int argc,char** argv){
 for(int n=2;n<=7;n++){
  Stats st;
  for(int a=0;a<(1<<(n*(n-1)/2));a++){
    Graph g(n);int l=0;
    for(int i=0;i<n;i++)for(int j=0;j<i;j++,l++)if(a>>l&1)g.flip(i,j);
    st.check(g);
  }
  st.print("labelled n="+to_string(n));
 }
 for(int p=1;p<argc;p++){
  ifstream in(argv[p]);assert(in);string line;Stats st;
  while(in>>line){
   if(line==">>graph6<<")continue;
   int n=line[0]-63,k=0; Graph g(n);
   assert(line.size()==size_t(1+(n*(n-1)/2+5)/6));
   for(int i=0;i<n;i++)for(int j=0;j<i;j++,k++)
    if(((line[1+k/6]-63)>>(5-k%6))&1)g.flip(i,j);
   st.check(g);
  }
  st.print(argv[p]);
 }
 for(int r=4;r<=6;r++){
  Stats st;
  for(int type=0;type<=2;type++)for(int expand=0;expand<=1;expand++){
   int k=2*r+type,n=k+2*expand; Graph g(n);
   auto image=[=](int i){return i==k?0:i;};
   for(int i=0;i<n;i++)for(int j=0;j<i;j++){
    int x=max(image(i),image(j)),y=min(image(i),image(j));
    if(x<2*r&&x!=y&&x/2==y/2)continue;
    if(x==2*r&&y%2==0)continue;
    if(x==2*r+1&&y==2*r)continue;
    g.flip(i,j);
   }
   assert(g.reduced()==r);st.check(g);
   if(r==4)for(int i=0;i<n;i++)for(int j=0;j<i;j++){
     g.flip(i,j);st.check(g);g.flip(i,j);
   }
  }
  st.print("examples r="+to_string(r));
 }
}
