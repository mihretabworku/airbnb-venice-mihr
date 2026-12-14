"""Analysis 1: Do 'problem listings' bring more VALUE than comparable normal listings?
Formulation F2+F3: the problem is WHICH listings, not how many.
Problem listing (structural, not outcome-based): host with 21+ listings, OR whole-building cluster
(same host, 3+ entire homes within ~15 m), OR licence code shared by different hosts / flats >200 m apart.
Value = guest rating, estimated annual revenue, nights booked (estimated occupancy).
Tools: (1) raw comparison, (2) OLS with controls (Z), (3) nearest-neighbour matching (ATT).
"""
import pandas as pd, numpy as np
d = pd.read_csv("data1/listings.csv.gz", low_memory=False)
out=[]; p=lambda *a: out.append(" ".join(map(str,a)))

# ---------- flags ----------
lic = d.license.fillna('').astype(str).str.strip()
d['cin'] = lic.where(lic.str.match(r'^IT\d{6}[A-Z]'))
g = d.dropna(subset=['cin']).groupby('cin')
spread = g[['latitude','longitude']].apply(lambda x: max((x.latitude.max()-x.latitude.min())*111000,(x.longitude.max()-x.longitude.min())*76600))
nh = g.host_id.nunique(); n = g.size()
bad_cin = set(n[(n>=2) & ((nh>1) | (spread>200))].index)
d['f_cin'] = d.cin.isin(bad_cin)
d['f_big'] = d.calculated_host_listings_count >= 21
d['cell'] = d.latitude.round(4).astype(str)+'_'+d.longitude.round(4).astype(str)
ent = d.room_type.eq('Entire home/apt')
cl = d[ent].groupby(['host_id','cell']).id.transform('size')
d['f_bldg'] = False; d.loc[cl.index, 'f_bldg'] = cl >= 3
d['P'] = d.f_big | d.f_bldg | d.f_cin

# ---------- sample & outcomes ----------
d['price_n'] = d.price.astype(str).str.replace(r'[\$,]','',regex=True).astype(float)
s = d[(d.number_of_reviews_ltm>0) & d.room_type.isin(['Entire home/apt','Private room'])].copy()
s['bathrooms'] = s.bathrooms_text.astype(str).str.extract(r'([\d.]+)')[0].astype(float)
s['bathrooms'] = s.bathrooms.fillna(0.5)  # 'half-bath' text
s = s[s.estimated_revenue_l365d.notna()]  # drop listings with no price/revenue (4%)
s['rev'] = s.estimated_revenue_l365d
s['nights'] = s.estimated_occupancy_l365d
s['rating'] = s.review_scores_rating
for c in ['accommodates','bedrooms','bathrooms']:
    s[c] = s[c].fillna(s[c].median())
s['entire'] = s.room_type.eq('Entire home/apt').astype(int)

p("="*70); p("ANALYSIS 1: value of 'problem listings' vs comparable listings (Sep 2026, active listings)")
p(f"Active listings analysed: {len(s):,} | problem listings: {s.P.sum():,} ({s.P.mean():.0%})")
p(f"  of which host 21+: {s.f_big.sum():,} | whole building: {s.f_bldg.sum():,} | suspicious licence: {s.f_cin.sum():,}")

# ---------- 1. raw ----------
p("\n[1] RAW COMPARISON (no controls)")
raw = s.groupby('P')[['rating','rev','nights','price_n','accommodates']].mean().round(2)
raw.index=['normal','problem']; p(raw.to_string())

# ---------- shares ----------
tot_rev = s.rev.sum()
p(f"\nShare of active listings that are 'problem': {s.P.mean():.1%}")
p(f"Share of estimated revenue they generate:     {s.loc[s.P,'rev'].sum()/tot_rev:.1%}")

# ---------- 2. OLS with controls ----------
def ols(y, X):
    m = ~np.isnan(y) & ~np.isnan(X).any(1)
    y, X = y[m], X[m]
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X@b; n,k = X.shape
    XtXi = np.linalg.pinv(X.T@X)
    V = XtXi @ (X.T * e**2) @ X @ XtXi * n/(n-k)   # HC1 robust
    return b, np.sqrt(np.diag(V)), n
nb = pd.get_dummies(s.neighbourhood_cleansed, drop_first=True).astype(float)
base = np.column_stack([np.ones(len(s)), s.P.astype(float), s.entire, s.accommodates, s.bedrooms, s.bathrooms, nb.values])
p("\n[2] REGRESSION WITH CONTROLS: Y = a + b*PROBLEM + controls (room type, size, neighbourhood FE)")
p("    b = difference between problem and comparable normal listings")
for y in ['rating','rev','nights']:
    b, se, n = ols(s[y].values.astype(float), base)
    t = b[1]/se[1]
    p(f"  {y:7s}: b = {b[1]:>10.2f}  (se {se[1]:.2f}, t = {t:.1f}, n = {n:,})")

# ---------- 3. matching ----------
p("\n[3] MATCHING: each problem listing paired with the most similar normal listing")
p("    exact match on neighbourhood + room type; nearest on guests, bedrooms, bathrooms, location")
feat = ['accommodates','bedrooms','bathrooms','latitude','longitude']
Z = s[feat].astype(float); Z = (Z-Z.mean())/Z.std()
res = []
for (nbh, rt), grp in s.groupby(['neighbourhood_cleansed','room_type']):
    T = grp[grp.P]; C = grp[~grp.P]
    if len(T)==0 or len(C)==0: continue
    zt, zc = Z.loc[T.index].values, Z.loc[C.index].values
    dist = ((zt[:,None,:]-zc[None,:,:])**2).sum(2)
    j = dist.argmin(1)
    for i,(ti) in enumerate(T.index):
        ci = C.index[j[i]]
        res.append([s.at[ti,'rating']-s.at[ci,'rating'], s.at[ti,'rev']-s.at[ci,'rev'], s.at[ti,'nights']-s.at[ci,'nights']])
r = pd.DataFrame(res, columns=['rating','rev','nights'])
p(f"  matched pairs: {len(r):,}")
for c in r:
    x = r[c].dropna(); p(f"  ATT {c:7s}: {x.mean():>10.2f}  (se {x.std()/np.sqrt(len(x)):.2f})")

# ---------- 4. by type ----------
p("\n[4] SAME REGRESSION, SEPARATELY BY TYPE OF PROBLEM LISTING")
for f in ['f_big','f_bldg','f_cin']:
    X = base.copy(); X[:,1] = s[f].astype(float)
    line=[]
    for y in ['rating','rev','nights']:
        b,se,n = ols(s[y].values.astype(float), X); line.append(f"{y} {b[1]:+.2f} (t {b[1]/se[1]:.1f})")
    p(f"  {f}: " + " | ".join(line))

txt="\n".join(out); print(txt); open("03_value_analysis_output.txt","w").write(txt)
