#pragma once
// Stage 3: six-primary-panel feature-region seam network. No primitive-specific
// vertex indices, world-aligned cut planes or polygon-count-dependent angles.
// Only a high-confidence Stage-2 ROUNDED_BOX classification is eligible.
// Label each triangle by its nearest intrinsic face-normal axis, then cut
// along six coherent region boundaries. Ties are resolved by the stable
// planar-core vertex identity order, not world-axis orientation. Cuts are committed
// only after six connected, disk-topology islands have been verified.
// This does not replace a true unfolding optimizer or handle arbitrary fillets.
static bool ruvTryRoundedBoxSeams(const ObjMesh&m,const MeshTopo&t,
                                 const std::vector<int>&component,std::set<EdgeKey>&cuts) {
    const RUVSurfaceReport r=ruvRecognizeSurfaces(m,t,component);
    if(!r.roundedBox) return false;
    std::vector<int> labels(m.faces.size(),-1);
    for(int f:component) {
        const Vec3 n=t.faceNormal[f];
        int best=0;
        double mx=-1;
        for(int a=0;a<3;a++){
            const double dp=dot(n,r.axes[a]);
            if(std::abs(dp)>mx+1e-12){mx=std::abs(dp);best=2*a+(dp<0);}
        }
        labels[f]=best;
    }
    std::set<EdgeKey> trialCuts;
    for(const auto&kv:t.edges){
        const auto&e=kv.second;
        if(e.faces.size()!=2)continue;
        const int f0=e.faces[0],f1=e.faces[1];
        if(labels[f0]<0||labels[f1]<0)continue;
        if(labels[f0]!=labels[f1])trialCuts.insert(e.key);
    }
    if(trialCuts.empty())return false;
    // Topology and island count gate: reject fragmented or non-disk regions.
    std::unordered_set<int> cf(component.begin(),component.end());
    auto chartFaces=faceRegionsAfterCuts(m,t,cf,trialCuts);
    if(chartFaces.size()!=6) {
        diag("rounded-box regions rejected: charts="+std::to_string(chartFaces.size()));
        return false;
    }
    for(const auto &chart:chartFaces){
        long long chi=0; int loops=0;
        regionCutTopology(m,t,chart,trialCuts,chi,loops);
        if(chi!=1||loops!=1){
            diag("rounded-box regions rejected: chi="+std::to_string(chi)+" loops="+std::to_string(loops));
            return false;
        }
    }
    diag("rounded-box regions accepted: charts=6 cuts="+std::to_string(trialCuts.size()));
    cuts=std::move(trialCuts); // transactional: never leak rejected candidates
    return true;
}
