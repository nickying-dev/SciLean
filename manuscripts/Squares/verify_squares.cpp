// Enumerate decimal arrays whose rows and columns are squares.
// g++ -O3 -std=c++17 verify_squares.cpp -o verify_squares
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

class Enumerator {
    int n;
    vector<int> order;
    vector<string> words;
    vector<vector<unsigned short>> allowed;
    vector<int> row, prefix;
    long long total=0, symmetric=0;
    void enumerate(int depth) {
        if (depth==n) {
            ++total;
            for (int i=0;i<n;++i)
                for (int j=0;j<i;++j)
                    if (words[row[i]][j]!=words[row[j]][i]) return;
            ++symmetric;
            return;
        }
        unsigned short masks[9]{};
        for (int j=0;j<n;++j) masks[j]=allowed[depth][prefix[j]];
        for (int i=0;i<(int)words.size();++i) {
            const string &w=words[i];
            bool ok=true;
            for (int j=0;j<n;++j)
                if ((masks[j]&(1u<<(w[j]-'0')))==0) {
                    ok=false;
                    break;
                }
            if (!ok) continue;
            row[order[depth]]=i;
            for (int j=0;j<n;++j) prefix[j]=10*prefix[j]+w[j]-'0';
            enumerate(depth+1);
            for (int j=0;j<n;++j) prefix[j]/=10;
        }
    }
public:
    void run(int size) {
        n=size;
        row.resize(n);
        prefix.resize(n);
        order.push_back(n-1);
        if (n>1) order.push_back(n-2);
        for (int i=0;i<n-2;++i) order.push_back(i);
        int power=1;
        for (int k=0;k<n;++k) {
            allowed.emplace_back(power,0);
            power*=10;
        }
        for (int a=1;a*a<power;++a) {
            if (a*a<power/10) continue;
            string s=to_string(a*a);
            words.push_back(s);
            int p=0;
            for (int j=0;j<n;++j) {
                int d=s[order[j]]-'0';
                allowed[j][p]|=1u<<d;
                p=p*10+d;
            }
        }
        enumerate(0);
        cout<<n<<" "<<total<<" "<<symmetric<<endl;
    }
};

int main(int argc,char **argv) {
    int maximum=argc>1?stoi(argv[1]):6;
    assert(1<=maximum&&maximum<=8);
    for (int i=1;i<=maximum;++i) Enumerator{}.run(i);
    for (vector<string> a:vector<vector<string>>{
         {"6441444","4000000","4840000","1000000","4410000","4000000","4000000"},
         {"472149441","225000000","196000000","100000000","100000000","100000000","400000000","400000000","100000000"}}) {
        bool nonsymmetric=false;
        for (int i=0;i<(int)a.size();++i) {
            string col;
            for (auto &w:a) col+=w.at(i);
            if (col!=a[i]) nonsymmetric=true;
            for (string v:{a[i],col}) {
                assert(v[0]!='0');
                int root=1;
                int target=stoi(v);
                while (root*root<target) ++root;
                assert(root*root==target);
            }
        }
        assert(nonsymmetric);
        cout<<"Verified witness of order "<<a.size()<<endl;
    }
}

