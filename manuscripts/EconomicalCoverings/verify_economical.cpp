// Finite checks only. The proof is independent of the program.
// g++ -std=c++17 -O2 verify_economical.cpp -o verify_economical
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>

using namespace std;
int choose2(int x){ return x*(x-1)/2; }
int bound(int n, int m, int r){
    if(!r) return m==n ? choose2(n) : -1;
    if(r==1) return m>=n ? -1 : (m==1 ? choose2(n) : (n-m)*(n-m+2)/2);
    int t=n-m+1;
    if(t<2*r) return -1;
    return r==2 ? t*(t-2)/2 : choose2(t-2*r+3)+2*r-3;
}

int main(){
    long long all=0;
    for(int n=1;n<=7;n++){
        int mask=(1<<n)-1, best[8][8], tested=0, exact=0;
        vector<int> sets[8];
        for(int b=1;b<=mask;b++) sets[__builtin_popcount(b)].push_back(b);
        for(auto &row:best) fill(begin(row),end(row),-1);
        for(int bits=0;bits<(1<<choose2(n));bits++){
            tested++;
            int adj[7]={}, ball[7], next[7];
            int e=__builtin_popcount(bits), pos=0, isolated=0;
            for(int i=0;i<n;i++){
                ball[i]=1<<i;
                for(int j=0;j<i;j++) if(bits&(1<<(pos++))){
                    adj[i]|=1<<j;
                    adj[j]|=1<<i;
                }
            }
            for(int i=0;i<n;i++) if(!adj[i]) isolated++;
            best[n][0]=max(best[n][0],e);
            int prev=n;
            for(int r=1;r<=n;r++){
                bool changed=false;
                for(int i=0;i<n;i++){
                    int s=ball[i];
                    for(int x=adj[i];x;x&=x-1) s|=ball[__builtin_ctz(x)];
                    next[i]=s;
                    if(s!=ball[i]) changed=true;
                }
                if(!changed) break;
                copy(next,next+n,ball);
                int gamma=prev;
                for(int k=1;k<gamma;k++){
                    for(int subset:sets[k]){
                        int u=0;
                        for(int x=subset;x;x&=x-1) u|=ball[__builtin_ctz(x)];
                        if(u==mask){ gamma=k; break; }
                    }
                }
                if(gamma<prev){
                    int mx=bound(n,gamma,r);
                    assert(mx>=0 && e<=mx);
                    best[gamma][r]=max(best[gamma][r],e);
                    if(r>=2 && e==mx){
                        // Every other component must be isolated. The largest
                        // ball of radius r must cover the whole nontrivial part.
                        assert(isolated==gamma-1);
                        int covered=0;
                        for(int i=0;i<n;i++) covered=max(covered,__builtin_popcount(ball[i]));
                        assert(covered==n-isolated);
                        exact++;
                    }
                }
                prev=gamma;
            }
        }
        for(int m=1;m<=n;m++) for(int r=0;r<=n;r++)
            assert(best[m][r]==bound(n,m,r));
        cout<<"n="<<n<<" labeled graphs="<<tested
            <<" extremal instances at radius >=2: "<<exact<<"\n";
        all+=tested;
    }
    cout<<"All "<<all<<" labeled graphs of orders 1 to 7 passed.\n";
}

