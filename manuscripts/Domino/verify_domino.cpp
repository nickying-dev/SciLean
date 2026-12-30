// Check the finite bounds in Domino.tex. Compile as C++17 with optimizations.
// A state consists of the spinner's value and the sorted list of exposed ends.
// The initial state has no ends. The spinner is -1 until the first double is
// played and -2 when all four branches are open. In the straight game, an isolated
// opening double uses the spinner field until another tile is played. Values 0,...,6 are single ends and 7+x means xx.
#include <algorithm>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
#include <utility>
#include <stdexcept>
using namespace std;

using Ends = pair<int, vector<int>>;
struct Arc { int tile, child, gain; };
using Key = pair<unsigned,int>;

struct Game {
    static constexpr int K=9, P=1<<K, Q=28-K;
    vector<pair<int,int>> tiles;
    int id[7][7];
    vector<Ends> nodes;
    vector<vector<Arc>> out;
    map<Ends,int> index;
    vector<unsigned char> bound;
    bool branch;

    int add(int spinner, vector<int> e) {
        sort(e.begin(),e.end());
        if (e.size()==4) spinner=-2;
        Ends key{spinner,e};
        auto [it,fresh]=index.emplace(key,int(nodes.size()));
        if (fresh) {
            nodes.push_back(key);
            out.push_back({});
        }
        return it->second;
    }

    void play(int from, int x, int y, int spinner, const vector<int>& ends) {
        int points=0;
        if (spinner>=0 && ends.size()<2) points+=2*spinner;
        for (int b:ends) points+=(b<7?b:2*(b-7));
        int to=add(spinner,ends);
        out[from].push_back({id[x][y],to,points%5==0?points/5:0});
    }

    Game(bool use_spinner):branch(use_spinner) {
        for (int x=0;x<=6;++x) tiles.push_back({x,x});
        tiles.push_back({0,5});
        tiles.push_back({1,6});
        for (int x=0;x<=6;++x)
            for (int y=x+1;y<=6;++y)
                if (y-x!=5) tiles.push_back({x,y});
        for (int i=0;i<28;++i) {
            auto [x,y]=tiles[i];
            id[x][y]=id[y][x]=i;
        }
        add(-1,{});
        for (auto [x,y]:tiles) {
            if (x!=y) play(0,x,y,-1,{x,y});
            else play(0,x,y,x,{});
        }
        for (int i=1;i<int(nodes.size());++i) {
            const auto [s,e]=nodes[i];
            if (s>=0) { // Open the next branch on the spinner
                for (int y=0;y<=6;++y) if (y!=s) {
                    auto f=e;
                    f.push_back(y);
                    if (branch) play(i,s,y,s,f);
                    else play(i,s,y,-1,{s+7,y});
                }
            }
            for (int j=0;j<int(e.size());++j) {
                if (j && e[j]==e[j-1]) continue;
                int x=e[j]%7;
                for (int y=0;y<=6;++y) {
                    auto f=e;
                    if (x==y && branch && s==-1) {
                        f.erase(f.begin()+j);
                        play(i,x,x,x,f);
                    } else {
                        f[j]=(x==y?7+x:y);
                        play(i,x,y,s,f);
                    }
                }
            }
        }
    }

    // U stores an upper bound in units of five. We retain the exact inventory
    // R of the nine exceptional tiles and only the number q of the others.
    // Returning zero for an impossible state is also a valid upper bound.
    unsigned char& U(int q, int R, int node) {
        return bound[(q*P+R)*nodes.size()+node];
    }

    void compute_bounds() {
        bound.resize((Q+1)*P*nodes.size());
        for (int q=0;q<=Q;++q) for (int R=0;R<P;++R) {
            for (int i=1;i<int(nodes.size());++i) {
                int best=0;
                for (auto [a,j,w] : out[i]) {
                    if (a<K) {
                        if (R & (1<<a))
                            best=max(best,w+U(q,R-(1<<a),j));
                    } else if (q) {
                        best=max(best,w+U(q-1,R,j));
                    }
                }
                U(q,R,i)=best;
            }
        }
    }

    int check(Arc opening, int target, uint64_t& count) {
        // Retain the greatest attainable score per exact state.
        map<Key,int> layer;
        unsigned all=(1u<<28)-1;
        layer[Key(all-(1u<<opening.tile),opening.child)]=opening.gain;
        for (int r=27;r>0;--r) {
            count+=layer.size();
            map<Key,int> next;
            for (auto [state,value]:layer) {
                auto [unused,i]=state;
                for (auto [a,j,w]:out[i]) if (unused&(1u<<a)) {
                    unsigned mask=unused-(1u<<a);
                    int R=mask&(P-1);
                    int q=r-1-int(bitset<K>(R).count());
                    if (value+w+U(q,R,j)<target) continue;
                    int& z=next[Key(mask,j)];
                    z=max(z,value+w);
                }
            }
            layer.swap(next);
        }
        int result=0;
        for (auto [state,value]:layer) result=max(result,value);
        return result;
    }

    void run() {
        compute_bounds();
        cout<<(branch?"Spinner":"Straight")<<", "<<nodes.size()<<" endpoint states\n";
        uint64_t count=0;
        for (auto e:out[0]) {
            auto [x,y]=tiles[e.tile];
            int threshold=branch?(x==y?97:98):40;
            int result=check(e,threshold,count);
            if (result) cout<<x<<y<<": "<<5*result<<"\n";
            bool hit=(x==2 && y==3) || (branch && ((x==1 && y==4) ||
                     (x==y && 1<=x && x<=3)));
            if (result != (hit ? threshold : 0))
                throw runtime_error("expected output differs");
        }
        cout<<"States examined: "<<count<<endl;
    }
};

int main() {
    Game(true).run();
    Game(false).run();
}

