#pragma once
// Stage 3.2 EXPERIMENTAL: optimize complete rounded-box fillet boundaries as
// graph edges, not individual triangle boundaries. This is deliberately an
// opt-in, rollback-safe candidate; the proven six-chart Stage 3.1 route stays
// the production default. The algorithm joins TWO nonadjacent planar-region
// pairs along whole feature boundaries, yielding four charts when valid.
//
// Only high-confidence six-panel rounded boxes with all twelve coherent
// region adjacency arcs are eligible. No arbitrary threshold tuning. If the
// candidate fails the feature-chain / disk / seam-graph checks, no seams change.
static bool ruvTryFourPanelFeatureNet(const ObjMesh&m,const MeshTopo&t,
                                      const std::vector<int>&component,
                                      std::set<EdgeKey>&cuts) {
    const RUVSurfaceReport r=ruvRecognizeSurfaces(m,t,component);
    if(!r.roundedBox || cuts.empty()) return false;
    std::vector<int> label(m.faces.size(),-1);
    for(int fi:component) {
        const Vec3 n=t.faceNormal[fi];
        int best=0; double maxDot=-1.0;
        for(int a=0;a<3;a++) {
            const double dp=dot(n,r.axes[a]);
            if(std::abs(dp)>maxDot+1e-12) {
                maxDot=std::abs(dp);best=2*a+(dp<0.0);
            }
        }
        label[fi]=best;
    }
    // Each region graph edge is the FULL physical seam running through a
    // single rounded fillet band (between two primary planar sectors).
    struct Joint {
        std::vector<EdgeKey> edges;
        double length=0.0;
    };
    std::map<std::pair<int,int>,Joint> joints;
    for(const EdgeKey&e:cuts) {
        const auto ei=t.edges.find(e);
        if(ei==t.edges.end() || ei->second.faces.size()!=2) return false;
        const int a=label[ei->second.faces[0]];
        const int b=label[ei->second.faces[1]];
        if(a<0 || b<0 || a==b || a/2==b/2) return false;
        const std::pair<int,int> k=std::minmax(a,b);
        auto&j=joints[k];
        j.edges.push_back(e);
        j.length+=len(m.vertices[e.a-1]-m.vertices[e.b-1]);
    }
    if(joints.size()!=12) {
        diag("stage3.2 candidate rejected: expected 12 feature boundaries, got " +
             std::to_string(joints.size()));
        return false;
    }
    // Check each feature boundary is a single, unbranched curve, preventing a
    // broken / fragmented fillet from being treated as one bond in the graph.
    for(const auto &kv:joints) {
        const auto&es=kv.second.edges;
        std::unordered_map<int,std::vector<int>> adj;
        for(const auto&e:es) {adj[e.a].push_back(e.b);adj[e.b].push_back(e.a);}
        int endpoints=0;
        for(const auto&v:adj) {
            if(v.second.size()==1) ++endpoints;
            else if(v.second.size()!=2) return false;
        }
        if(endpoints!=2) return false;
        std::unordered_set<int> visited;
        std::queue<int> q;
        q.push(adj.begin()->first);
        visited.insert(adj.begin()->first);
        while(!q.empty()) {
            const int v=q.front();q.pop();
            for(int u:adj[v]) if(visited.insert(u).second) q.push(u);
        }
        if(visited.size()!=adj.size()) return false;
    }
    // Choose which TWO whole fillet bonds to leave uncut. The two bonds must
    // touch four DISTINCT panels, avoiding a three-panel junction with a
    // dangling/branched cut at a rounded box corner. Maximize saved physical
    // seam length; ties are quantized for pose/tessellation stability and
    // resolved by intrinsic region IDs, never a world-space direction.
    double boundingSize=0.0;
    Vec3 low{1e100,1e100,1e100},high{-1e100,-1e100,-1e100};
    std::unordered_set<int> verts;
    for(int f:component) for(const auto&c:m.faces[f].c) verts.insert(c.v);
    for(int vi:verts) {
        const Vec3&v=m.vertices[vi-1];
        low.x=std::min(low.x,v.x);low.y=std::min(low.y,v.y);low.z=std::min(low.z,v.z);
        high.x=std::max(high.x,v.x);high.y=std::max(high.y,v.y);high.z=std::max(high.z,v.z);
    }
    boundingSize=len(high-low);
    if(!(boundingSize>1e-12)) return false;
    const double lengthQuantum=std::max(1e-12,1e-8*boundingSize);
    std::pair<int,int> keep0{-1,-1},keep1{-1,-1};
    long long bestQuantized=std::numeric_limits<long long>::min();
    for(auto a=joints.begin();a!=joints.end();++a) {
        for(auto b=std::next(a);b!=joints.end();++b) {
            const auto&u=a->first;const auto&v=b->first;
            if(u.first==v.first||u.first==v.second||u.second==v.first||u.second==v.second) continue;
            const double saved=a->second.length+b->second.length;
            const long long quantized=(long long)std::llround(saved/lengthQuantum);
            if(quantized>bestQuantized) {
                bestQuantized=quantized;
                keep0=u;keep1=v;
            }
        }
    }
    if(keep0.first<0 || keep1.first<0) return false;
    std::set<EdgeKey> trial=cuts;
    for(const auto &kv:joints) if(kv.first==keep0||kv.first==keep1) {
        for(const auto&e:kv.second.edges) trial.erase(e);
    }
    // Reject any dangling seam fragments. Splitting/joining is transactional.
    std::unordered_map<int,int> degree;
    for(const auto&e:trial) {++degree[e.a];++degree[e.b];}
    for(const auto&kv:degree) if(kv.second<2 || kv.second>3) {
        diag("stage3.2 candidate rejected: dangling or high-degree seam junction");
        return false;
    }
    const std::unordered_set<int> cf(component.begin(),component.end());
    const auto charts=faceRegionsAfterCuts(m,t,cf,trial);
    if(charts.size()!=4) {
        diag("stage3.2 candidate rejected: expected 4 charts, got " + std::to_string(charts.size()));
        return false;
    }
    for(const auto&chart:charts) {
        long long chi=0;int boundaryLoops=0;
        regionCutTopology(m,t,chart,trial,chi,boundaryLoops);
        if(chi!=1 || boundaryLoops!=1) {
            diag("stage3.2 candidate rejected: non-disk chart");
            return false;
        }
    }
    diag("stage3.2 candidate accepted: 12 coherent feature boundaries, 2 joined pairs; " +
         std::to_string(cuts.size()) + " -> " + std::to_string(trial.size()) +
         " cut edges, 6 -> 4 charts");
    cuts.swap(trial);
    return true;
}
