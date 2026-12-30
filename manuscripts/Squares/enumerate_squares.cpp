// g++ -std=c++17 -O3 enumerate_squares.cpp -o enumerate_squares
// Usage: ./enumerate_squares 7       (orders 1,...,7)
//        ./enumerate_squares 8       (also order 8, considerably slower)
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <vector>

using namespace std;
using State=array<int,8>;

struct Node {
    int child[10]{};
    vector<int> words;
};

struct Choice {
    State remaining{};
    int word;
    int next;
};

struct Pool {
    vector<Choice> choices;
    int first[10];
};

struct PairOfWords { int u,v; };
using LastSquare=array<int,4>;

class Enumerator {
    int n;
    vector<Node> nodes{1};
    int suffix[100]{};
    vector<State> digits;
    map<LastSquare,vector<PairOfWords>> strips;
    Pool options[8][2];
    State rows{},columns{};
    uint64_t count=0,symmetric=0;

    void make_words() {
        int bound=1;
        for (int i=0;i<n;++i) bound*=10;
        for (int r=1;r*r<bound;++r) {
            if (r*r<bound/10) continue;
            int id=static_cast<int>(digits.size());
            string w=to_string(r*r);
            State word{};
            for (int j=0;j<n;++j) word[j]=w[j]-'0';
            digits.push_back(word);
            int h=r*r%100;
            if (!suffix[h]) {
                suffix[h]=static_cast<int>(nodes.size());
                nodes.emplace_back();
            }
            int u=suffix[h];
            for (int j=0;j<n-2;++j) {
                nodes[u].words.push_back(id);
                int d=word[j];
                if (!nodes[u].child[d]) {
                    nodes[u].child[d]=static_cast<int>(nodes.size());
                    nodes.emplace_back();
                }
                u=nodes[u].child[d];
            }
            nodes[u].words.push_back(id);
        }
        for (auto &p:options)
            for (auto &pool:p) pool.choices.resize(digits.size());
    }

    // Given two full words, form the two-digit number in position j.
    int pair_at(int u,int v,int j) const {
        return 10*digits[u][j]+digits[v][j];
    }

    void make_strips() {
        int m=static_cast<int>(digits.size());
        for (int u=0;u<m;++u) for (int v=0;v<m;++v) {
            bool possible=true;
            for (int j=0;j<n;++j) {
                if (!suffix[pair_at(u,v,j)]) {
                    possible=false;
                    break;
                }
            }
            if (!possible) continue;
            LastSquare q{digits[u][n-2],digits[u][n-1],
                         digits[v][n-2],digits[v][n-1]};
            strips[q].push_back({u,v});
        }
    }

    // All candidate words are grouped by the digit at their diagonal cell.
    // A candidate row determines the next state of each remaining column.
    // Interchanging X and Y gives exactly the same procedure for a column.
    bool choices(int i,const State &X,const State &Y,Pool &pool) {
        for (int &h:pool.first) h=-1;
        int size=0;
        for (int w:nodes[X[i]].words) {
            Choice &c=pool.choices[size];
            bool ok=true;
            for (int j=i+1;j<n-2;++j) {
                c.remaining[j]=nodes[Y[j]].child[digits[w][j]];
                if (!c.remaining[j]) {
                    ok=false;
                    break;
                }
            }
            if (!ok) continue;
            int d=digits[w][i];
            c.word=w;
            c.next=pool.first[d];
            pool.first[d]=size++;
        }
        return size>0;
    }

    void enumerate(int i,const State &X,const State &Y) {
        if (i==n-2) {
            ++count;
            if (rows==columns) ++symmetric;
            return;
        }
        Pool &p=options[i][0],&q=options[i][1];
        if (!choices(i,X,Y,p)||!choices(i,Y,X,q)) return;
        for (int d=0;d<10;++d) {
            if (q.first[d]<0) continue;
            for (int a=p.first[d];a>=0;a=p.choices[a].next) {
                const Choice &x=p.choices[a];
                rows[i]=x.word;
                for (int b=q.first[d];b>=0;b=q.choices[b].next) {
                    const Choice &y=q.choices[b];
                    columns[i]=y.word;
                    enumerate(i+1,y.remaining,x.remaining);
                }
            }
        }
    }

public:
    void run(int size) {
        n=size;
        make_words();
        make_strips();
        for (auto &entry:strips) {
            LastSquare q=entry.first;
            swap(q[1],q[2]);
            auto other=strips.find(q);
            if (other==strips.end()) continue;
            for (auto h:entry.second) for (auto v:other->second) {
                rows[n-2]=h.u; rows[n-1]=h.v;
                columns[n-2]=v.u; columns[n-1]=v.v;
                State X{},Y{};
                for (int j=0;j<n-2;++j) {
                    X[j]=suffix[pair_at(v.u,v.v,j)];
                    Y[j]=suffix[pair_at(h.u,h.v,j)];
                }
                enumerate(0,X,Y);
            }
        }
        cout<<n<<" "<<count<<" "<<symmetric<<" "<<count-symmetric<<endl;
    }
};

int main(int argc,char **argv) {
    int last=argc>1?stoi(argv[1]):7;
    if (last<1 || last>8) return 1;
    cout<<"n total symmetric nonsymmetric\n1 3 3 0"<<endl;
    for (int n=2;n<=last;++n) Enumerator{}.run(n);
}

