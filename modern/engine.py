"""Reproducible, provider-level anomaly triage on entirely simulated claims."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

FEATURES = ["claims_per_member", "mean_paid", "repeat_share", "consultation_share", "obstetrics_share"]
LABELS = dict(zip(FEATURES, ["Claims per member", "Mean paid per claim", "Same-day repeat share", "Consultation share", "Obstetrics share"]))
CATEGORIES = ["Consultation", "Delivery", "Gynaecology", "Obstetrics"]

def simulate(seed=42, providers=72, anomalies=8, prefix="DEMO"):
    """Return synthetic claim lines and a separate simulation-only truth table."""
    if not 0 <= anomalies < providers or providers < 4:
        raise ValueError("Require at least four providers and fewer anomalies than providers")
    rng = np.random.default_rng(seed)
    injected = set(rng.choice(providers, anomalies, replace=False))
    records, truth = [], []
    for i in range(providers):
        provider = f"{prefix}-{i+1:03d}"
        special = i % 3
        probs = [[.60,.04,.25,.11],[.32,.10,.10,.48],[.32,.03,.55,.10]][special]
        members = int(rng.integers(30, 75))
        mean = [3,5,4][special] * rng.uniform(.8,1.2)
        pattern = ("elevated volume", "elevated payment", "repeat-heavy")[i%3] if i in injected else "none"
        truth.append({"provider_id":provider,"injected_pattern":pattern})
        for j in range(members):
            member = f"{provider}-M{j+1:03d}"
            count = max(1, int(rng.poisson(mean * (2.5 if pattern=="elevated volume" else 1))))
            recent = None
            for _ in range(count):
                if recent and rng.random() < (.58 if pattern=="repeat-heavy" else .035):
                    day, cat = recent
                else:
                    day = int(rng.integers(0,90))
                    cat = str(rng.choice(CATEGORIES,p=probs))
                recent = (day,cat)
                paid = rng.lognormal(np.log(dict(zip(CATEGORIES,[125,1150,280,190]))[cat]),.30)
                if pattern=="elevated payment":
                    paid *= 3
                records.append((provider,member,day,cat,round(paid,2)))
    return pd.DataFrame(records,columns=["provider_id","member_id","day","category","paid"]), pd.DataFrame(truth)

def features(claims):
    required = {"provider_id","member_id","day","category","paid"}
    if not required.issubset(claims) or claims.empty:
        raise ValueError("Missing required fields or empty claims")
    if claims[list(required)].isna().any().any() or (claims.paid<0).any() or not np.isfinite(claims.paid).all():
        raise ValueError("Missing, negative or non-finite values")
    c = claims.copy()
    c["repeat"] = c.duplicated(["provider_id","member_id","day","category"])
    c["consultation"] = c.category.eq("Consultation")
    c["obstetrics"] = c.category.eq("Obstetrics")
    f = c.groupby("provider_id").agg(claims=("paid","size"),members=("member_id","nunique"),
        total_paid=("paid","sum"),mean_paid=("paid","mean"),repeat_share=("repeat","mean"),
        consultation_share=("consultation","mean"),obstetrics_share=("obstetrics","mean"))
    f["claims_per_member"] = f.claims / f.members
    return f.reset_index()

def percentile(reference, values):
    return np.searchsorted(np.sort(reference), values, side="right") / len(reference) * 100

def analyze(reference, candidate, seed=42):
    """Fit on reference providers only; reuse the fitted objects for both scores."""
    ref, out = features(reference), features(candidate)
    scaler = StandardScaler().fit(ref[FEATURES])
    xref, x = scaler.transform(ref[FEATURES]), scaler.transform(out[FEATURES])
    pca = PCA(n_components=2, random_state=seed).fit(xref)
    zref, z = pca.transform(xref), pca.transform(x)
    km = KMeans(n_clusters=3, n_init=20, random_state=seed).fit(zref)
    forest = IsolationForest(n_estimators=150, random_state=seed).fit(xref)
    distances = km.transform(z).min(axis=1)
    dist_rank = percentile(km.transform(zref).min(axis=1), distances)
    iso_rank = percentile(-forest.score_samples(xref), -forest.score_samples(x))
    # Equal weighting is illustrative, not a validated risk probability.
    out["score"] = ((dist_rank + iso_rank)/2).round(1)
    out["distance_rank"], out["isolation_rank"] = dist_rank.round(1), iso_rank.round(1)
    out["cluster"] = km.predict(z) + 1
    out["pc1"],out["pc2"] = z[:,0],z[:,1]
    out["distance"] = distances
    out["priority"] = np.select([out.score>=95,out.score>=80],["High","Elevated"],default="Routine")
    out["signal"] = [LABELS[FEATURES[j]] + (" above" if row[j]>0 else " below") + " reference mean"
        for row in x for j in [int(np.argmax(np.abs(row)))]]
    # Traceable standardized feature differences; not causal explanations.
    out["deviations"] = [dict(zip(FEATURES, np.round(row,2).tolist())) for row in x]
    out = out.sort_values(["score","provider_id"],ascending=[False,True]).reset_index(drop=True)
    diagnostics = {"variance":float(pca.explained_variance_ratio_.sum()*100),
        "components":(pca.explained_variance_ratio_*100).tolist(),
        "silhouette":float(silhouette_score(zref,km.labels_)),
        "reference_providers":len(ref), "candidate_providers":len(out)}
    return out, diagnostics

def demo(seed=42):
    reference,_ = simulate(seed,providers=90,anomalies=0,prefix="REF")
    claims,truth = simulate(seed+1,providers=72,anomalies=8,prefix="SIM")
    scores, info = analyze(reference,claims,seed)
    evaluated = scores.merge(truth,on="provider_id",validate="one_to_one")
    top = evaluated.head(10)
    hits = int(top.injected_pattern.ne("none").sum())
    info.update(claims=len(claims), members=int(claims.member_id.nunique()),
        injected=int(truth.injected_pattern.ne("none").sum()),top10_hits=hits,
        high=int(scores.priority.eq("High").sum()),top10_precision=hits/len(top))
    # Truth used strictly for aggregate simulation evaluation, not browser case ranking.
    return claims,scores,info
