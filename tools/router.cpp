// Negotiated-congestion escape router on a 0.05 mm XY grid. Fixed copper and pad constraints
// are immutable. Each net is re-grown as a tree in its own stiffened region.
#include <bits/stdc++.h>
using namespace std;
constexpr int W=864, H=824, L=W*H, INF=1e9;
using Path=vector<int>;
struct Group { Path pts; bool ground; };
struct Net { string name; vector<Group> groups; vector<Path> paths; bool dirty=true; };
map<string,int> indexFor;
vector<Net> nets(1);
int id(string n,int radio) {
    if(n=="-")return -1;
    int &i=indexFor[n+to_string(radio)];
    if(!i){i=nets.size();nets.push_back({n,{},{}});}
    return i;
}
struct Cell{int owner=0,used=0,hist=0;};
Cell cells[3*L];
int cost[2*L],prevNode[2*L],root[2*L],viaBan[L],serial;
int X(int a){return a%W;}
int Y(int a){return a%L/W;}
int I(int x,int y,int z=0){return x+y*W+z*L;}
int oct(int a,int b){
    int dx=abs(X(a)-X(b)),dy=abs(Y(a)-Y(b));
    return 10*max(dx,dy)+4*min(dx,dy);
}
void block(int p,int n){
    auto &o=cells[p].owner;
    if(!o)o=n;else if(o!=n)o=-1;
}
void obstacle(int n,int z,double x,double y,double x1,double y1,double r,bool rect,bool hole=false){
    double a=x1-x,b=y1-y;
    for(int i=max(0,int((min(x,x1)-r-.65)*20));i<=min(W-1,int((max(x,x1)+r+.65)*20));i++)
    for(int j=max(0,int((min(y,y1)-r-.65)*20));j<=min(H-1,int((max(y,y1)+r+.65)*20));j++){
        double u=i*.05-x,v=j*.05-y,t=clamp((a*u+b*v)/max(1e-14,a*a+b*b),0.,1.);
        double d=(rect?hypot(max({0.,-u,u-a}),max({0.,-v,v-b})):hypot(u-t*a,v-t*b))-r;
        int q=I(i,j);
        if(d < (rect?.30:.15)-1e-6){
            if(z!=1)block(q,n);
            if(z!=0)block(q+L,n);
        }
        if(d < (rect?.475:.325)-1e-6)block(q+2*L,(rect && d<.345)||hole?-1:n);
    }
}
int stepDir[]={1,W+1,W,W-1,-1,-W-1,-W,1-W};
vector<int> influence[3],ownVia;
template<class T> void records(const string &path,T read){
    ifstream input(path);
    if(!input)throw runtime_error("Cannot open "+path);
    string line;
    int number=0;
    while(getline(input,line)){
        ++number;
        istringstream row(line);
        if(!read(row)||!(row>>ws).eof())
            throw runtime_error("Invalid "+path+" line "+to_string(number));
    }
    if(input.bad()||!number)throw runtime_error("Cannot read "+path);
}
void setup(){
    fill(cost,cost+2*L,INF);
    for(int x=-12;x<=12;x++)for(int y=-12;y<=12;y++){
        double d=hypot(x,y)*.05;
        int off=x+y*W;
        if(d<.19999){influence[0].push_back(off);influence[1].push_back(off);}
        if(d<.37499)for(int z=0;z<2;z++){
            influence[z].push_back(off+(2-z)*L);
            influence[2].push_back(off+(z-2)*L);
        }
        if(d<.54999)influence[2].push_back(off);
        if(d<.44999)ownVia.push_back(off);
    }
    for(int x=0;x<W;x++)for(int y=0;y<H;y++){
        int q=I(x,y);
        int edgeX=max({30-x,x-830,0}),edgeY=max({30-y,y-790,0});
        if(x<15||x>845||y<15||y>805||(x>343&&x<547)||(x>=530&&y>680)||hypot(edgeX,edgeY)>17)block(q+2*L,-1);
        if(x<10||x>850||y<10||y>810||(x>344&&x<546)||(x>=530&&y>685)||hypot(edgeX,edgeY)>20){
            block(q,-1);block(q+L,-1);
        }
        // The pressure sensor has a single grouped coverlay window.
        if(x>=38&&x<=96&&y>=574&&y<=632)block(q+2*L,-1);
        if(x>=41&&x<=119&&y>=203&&y<=247&&(x==54||x==80||x==105))block(q,-1);
        // Preserve the data and oscillator return paths.
        if((x>=163&&x<=216&&y>=31&&y<=311)||(x>=138&&x<=225&&y>=500&&y<=586)){
            block(q+L,-1);block(q+2*L,-1);
        }
    }
    string s,n;int z,radio,through,count;double x,y,u,v,w;
    records("build/groups",[&](istream &in){
        if(!(in>>n>>radio>>through>>count)||n=="-"||count<=0||
           (radio!=0&&radio!=1)||(through!=0&&through!=1))return false;
        Group g;g.ground=through;
        while(count--){
            int a,b;
            if(!(in>>a>>b>>z)||a<0||a>=W||b<0||b>=H||z<0||z>1)return false;
            g.pts.push_back(I(a,b,z));
        }
        nets[id(n,radio)].groups.push_back(g);
        return true;
    });
    records("build/pads",[&](istream &pads){
        if(!(pads>>s>>n>>x>>y>>u>>v>>z)||u<=0||v<=0||z<0||z>1)return false;
        obstacle(id(n,x>22),z?2:0,x-u/2,y-v/2,x+u/2,y+v/2,0,true);
        return true;
    });
    records("build/fixed",[&](istream &fixed){
        if(!(fixed>>n>>z>>x>>y>>u>>v>>w)||z<0||z>2||w<=0)return false;
        if(x<22&&u>22){obstacle(id(n,0),z,x,y,22,y,w/2,false);x=22.001;}
        obstacle(id(n,x>22),z,x,y,u,v,w/2,false,z==2);
        return true;
    });
}
template<class T> void visit(const Net &net,T fn) {
    for(auto &path:net.paths){
        int prev=-1;
        for(int p:path){
            fn(p);
            if(prev!=-1&&abs(prev-p)==L)fn(p%L+2*L);
            prev=p;
        }
    }
}
void mark(const Net&net,int delta){
    visit(net,[&](int p){for(int d:influence[p/L]) cells[p+d].used+=delta;});
}
int penalty;
bool finish=false;
bool reachable[L];
// Only accept return vias with an unobstructed route back to the plane edge.
void flood(int net,int x){
    fill(reachable,reachable+L,false);
    Path q{I(x,50)};
    reachable[q.front()]=true;
    for(int j=0;j<(int)q.size();++j){
        int p=q[j];
        for(int d:{-W,-1,1,W}){
            int a=p+d;
            if(reachable[a])continue;
            bool safe=true;
            for(int t:{-W,-1,1,W,0}){
                auto &c=cells[a+t+L];
                if(c.used||(c.owner&&c.owner!=net))safe=false;
            }
            if(safe){reachable[a]=true;q.push_back(a);}
        }
    }
}
struct Node {
    int est,dist,p;
    bool operator<(const Node &b)const{return est>b.est || (est==b.est&&dist<b.dist);}
};
Path search(int net,const Path&start,const Path&target,bool ground){
    serial++;
    int goal=target.empty()?start.front():target.front();
    for(int t:target)root[t]=serial;
    priority_queue<Node> q;
    Path visited;
    auto push=[&](int p,int last,int g){
        if(g>=cost[p])return;
        if(cost[p]==INF)visited.push_back(p);
        cost[p]=g;prevNode[p]=last;
        q.push({g+(ground?0:oct(p,goal)),g,p});
    };
    for(int a:start)if(!cells[a].owner||cells[a].owner==net)push(a,-1,0);
    Path res;
    bool fast=nets[net].name.starts_with("QSPI")||nets[net].name.starts_with("X");
    while(!q.empty()){
        auto [f,g,p]=q.top();q.pop();
        if(cost[p]!=g)continue;
        if(root[p]==serial||(ground&&p>=L)){
            while(p!=-1){res.push_back(p);p=prevNode[p];}
            break;
        }
        int dir=prevNode[p]==-1?0:p-prevNode[p];
        for(int d:stepDir){
            int a=p+d;
            auto &c=cells[a];
            if((c.owner&&c.owner!=net)||(finish&&c.used))continue;
            int ext=(abs(d)==W||abs(d)==1)?10:14;
            if(dir&&dir!=d&&abs(dir)!=L)ext+=32;
            if(a>=L)ext+=fast?9:4;
            if(c.used)ext+=penalty;
            push(a,p,g+ext+c.hist);
        }
        int v=p%L;
        auto &c=cells[v+2*L];
        if((!finish||(!c.used&&reachable[v]))&&!viaBan[v]&&(!c.owner||c.owner==net)){
            int a=p>=L?v:v+L;
            if(!cells[a].owner||cells[a].owner==net)
                push(a,p,g+(ground?260:fast?1200:620)+c.hist+(c.used?penalty*10:0));
        }
    }
    for(int p:visited)cost[p]=INF;
    return res;
}
void route(int i){
    auto &net=nets[i];
    mark(net,-1);
    net.paths.clear();
    bool ground=net.name=="GND";
    vector<Group> groups=net.groups;
    Path tree,ban;
    if(ground){
        if(finish)flood(i,X(groups[0].pts[0])>440?835:25);
        for(auto &g:groups)if(g.ground)tree.insert(tree.end(),g.pts.begin(),g.pts.end());
        erase_if(groups,[](auto &g){return g.ground;});
    }else if(!groups.empty()){
        auto it=max_element(groups.begin(),groups.end(),[](auto &a,auto &b){return a.pts.size()<b.pts.size();});
        tree=it->pts;groups.erase(it);
    }
    while(!groups.empty()){
        int best=INF,k=0;
        if(!ground)for(int j=0;j<(int)groups.size();j++)
            for(int a:tree)for(int t:groups[j].pts)if(oct(a,t)<best){best=oct(a,t);k=j;}
        auto &g=groups[k];
        Path path=ground?search(i,g.pts,tree,true):search(i,tree,g.pts,false);
        if(path.empty()){
            int a=g.pts.front();
            cerr<<"No escape "<<net.name<<" "<<X(a)*.05<<" "<<Y(a)*.05<<" owner "<<cells[a].owner<<"\n";
            throw runtime_error("Routing incomplete");
        }
        int last=-1;
        for(int a:path){
            if(last!=-1&&abs(a-last)==L)
                for(int d:ownVia){viaBan[a%L+d]++;ban.push_back(a%L+d);}
            last=a;
        }
        tree.insert(tree.end(),path.begin(),path.end());
        tree.insert(tree.end(),g.pts.begin(),g.pts.end());
        net.paths.push_back(move(path));
        groups.erase(groups.begin()+k);
    }
    for(int a:ban)viaBan[a]--;
    mark(net,1);
}
void dump(){
    ofstream o("build/routes");
    o.exceptions(ios::failbit|ios::badbit);
    for(auto &n:nets)for(auto &path:n.paths){
        for(int j=1;j<(int)path.size();){
            int a=path[j-1],d=path[j]-a;
            while(j+1<(int)path.size()&&path[j+1]-path[j]==d)j++;
            int b=path[j++];bool via=abs(d)==L;
            o<<n.name<<" "<<(via?2:a/L)<<" "<<X(a)*.05<<" "<<Y(a)*.05<<" "<<X(b)*.05<<" "<<Y(b)*.05<<" "<<(via?.45:.1)<<"\n";
        }
    }
    o.close();
}
int main(int argc,char**argv) try {
    setup();
    mt19937 gen(argc>1?atoi(argv[1]):2350);
    vector<int> order;
    for(int i=1;i<(int)nets.size();i++)if(!nets[i].groups.empty())order.push_back(i);
    for(int iter=0;iter<80;iter++){
        penalty=min(1500,25+iter*19);
        if(iter)shuffle(order.begin(),order.end(),gen);
        for(int i:order)if(nets[i].dirty||iter%13==0)route(i);
        int hits=0;
        cerr<<iter<<" ";
        for(int i:order){
            auto &n=nets[i];
            n.dirty=false;
            mark(n,-1);
            visit(n,[&](int p){
                if(!cells[p].used)return;
                n.dirty=true;hits++;
                int radius=p>=2*L?6:3;
                for(int x=-radius;x<=radius;x++)for(int y=-radius;y<=radius;y++)
                    cells[p+I(x,y)].hist+=p>=2*L?120:8;
            });
            mark(n,1);
            if(n.dirty)cerr<<n.name<<" ";
        }
        cerr<<"conflicts "<<hits<<endl;
        if(!hits){
            finish=true;
            for(int i:order)if(nets[i].name=="GND")route(i);
            dump();
            return 0;
        }
    }
    cerr<<"Routing incomplete after 80 iterations\n";
    return 1;
}catch(const exception &e){
    cerr<<e.what()<<"\n";
    return 1;
}
