// Independent finite check of the spanning forest theorem.
// g++ -std=c++17 -O2 verify_frames.cpp -o verify_frames
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
int choose2(int n){ return n*(n-1)/2; }

int formula(int n,int k){
    if(k<2 || n==1) return 0;
    if(k>=n-1) return choose2(n);
    return choose2(k+1)+max(n-k-1,k/2);
}
int main(){
    for(int n=1;n<=7;n++){
        int m=choose2(n), all=1<<m;
        // A forest gets the lexicographic score (#edges,#degree-1 vertices).
        // At most seven leaves, so use multiplier 8.
        vector<int> score(all), nontrivial(all), isolated(all), mx(n+1,-1);
        for(int b=0;b<all;b++){
            int ce=__builtin_popcount(b);
            int deg[7]={},c[7]={},idx=0;
            for(int i=0;i<n;i++) c[i]=i;
            for(int i=0;i<n;i++) for(int j=0;j<i;j++,idx++){
                if(!(b & (1<<idx))) continue;
                deg[i]++; deg[j]++;
                int a=c[i], t=c[j];
                for(int u=0;u<n;u++) if(c[u]==a) c[u]=t;
            }
            int leaves=0, groups=0;
            for(int i=0;i<n;i++){
                groups+=c[i]==i;
                leaves+=deg[i]==1;
                isolated[b]+=!deg[i];
            }
            nontrivial[b]=groups-isolated[b];
            if(ce==n-groups) score[b]=8*ce+leaves;
        }
        // Subset maxima. An acyclic subset of maximum size has the
        // same components as the original graph, hence is a frame.
        for(int j=0;j<m;j++) for(int b=0;b<all;b++) if(b&(1<<j))
            score[b]=max(score[b],score[b^(1<<j)]);
        for(int b=0;b<all;b++){
            int l=score[b]%8, ce=__builtin_popcount(b);
            for(int k=l;k<=n;k++){
                mx[k]=max(mx[k],ce);
                if(k>=2 && k<=n-2 && ce==formula(n,k)){
                    assert(nontrivial[b]==1);
                    if(isolated[b]) assert(isolated[b]==n-k-2);
                }
            }
        }
        cout<<"n="<<n<<" maxima (k=0..n):";
        for(int k=0;k<=n;k++){
            assert(mx[k]==formula(n,k));
            cout<<" "<<mx[k];
        }
        cout<<"\n";
    }
}

