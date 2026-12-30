// g++ -O3 -std=c++17 angles.cpp -o angles && ./angles
// The vertices in a path are actual squares in the top or bottom half.
// The mask records which half-turn pairs have not yet been visited.
#include <algorithm>
#include <vector>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
using namespace std;
using Mask=uint32_t;
int rep(int i) {return min(i,63-i);}
Mask bit(int i) {return Mask(1)<<rep(i);}
int first(Mask &m) {int i=__builtin_ctz(m); m&=m-1; return i;}
vector<int> lift[64][32];
Mask adj[64];
int path[64], witness[6][32];
long long hist[6][65], lines[33], nodes, complete[2];
bool jump(int i,int j) {
  return abs((i/8-j/8)*(i%8-j%8))==2;
}
int type(int i,int j,int k) {
  int a=(i/8-j/8)*(k/8-j/8)+(i%8-j%8)*(k%8-j%8);
  static int h[]={5,4,3,-1,-1,2,-1,-1,1,0};
  assert(-5<=a && a<=4 && h[a+5]>=0);
  return h[a+5];
}
void record() {
  int count[6]{}, t=0;
  for(int i=0;i<32;i++) path[32+i]=63-path[i];
  for(int i=0;i<32;i++) {
    int a=type(path[(i+63)%64],path[i],path[i+1]);
    count[a]+=2;
    if(a==5 && type(path[i],path[i+1],path[i+2])==5) t+=2;
  }
  lines[t]++;
  for(int a=0;a<6;a++) {
    if(hist[a][count[a]]++==0) {
      bool top=true;
      for(int j=count[a]+1;j<=64;j++) if(hist[a][j]) top=false;
      if(top) for(int j=0;j<32;j++) witness[a][j]=path[j];
    }
  }
}
void search(int d,Mask unused) {
  nodes++;
  int x=path[d-1];
  Mask choices=unused&adj[x];
  if(!choices) return;
  if(unused==bit(17)) {
    for(int w:lift[x][17]) {
      path[d]=w;
      bool odd=(path[d]==63-17);
      complete[odd]++;
      if(odd) record();
    }
    return;
  }
  choices&=~bit(17);
  if(!(adj[17]&unused)) return;
  Mask internal=unused&~bit(17);
  while(internal) {
    int y=first(internal);
    Mask s=adj[y]&unused;
    if(!s) return;
    if((s&(s-1))==0) {
      choices&=bit(y);
      if(!choices) return;
    }
  }
  while(choices) {
    int y=first(choices);
    for(int w:lift[x][y]) {
      path[d]=w;
      search(d+1,unused^bit(y));
    }
  }
}
int main() {
  for(int i=0;i<64;i++)for(int j=0;j<64;j++)if(jump(i,j)) {
    assert(rep(i)!=rep(j));
    lift[i][rep(j)].push_back(j);
    adj[i]|=bit(j);
  }
  path[0]=0;path[1]=10;
  search(2,~(bit(0)|bit(10)));
  cout<<"nodes "<<nodes<<", even "<<complete[0]<<", odd "<<complete[1]<<"\n";
  for(int h=0;h<6;h++) {
    cout<<h+1;
    for(int n=0;n<=64;n++) if(hist[h][n]) assert(hist[h][n]%4==0),cout<<" "<<n<<":"<<hist[h][n]/4;
    cout<<"\n";
    for(int j=0;j<32;j++) cout<<witness[h][j]<<" ";
    cout<<"\n";
  }
  cout<<"lines";
  for(int n=0;n<=32;n++) if(lines[n]) cout<<" "<<n<<":"<<lines[n]/4;
  cout<<"\n";
}
