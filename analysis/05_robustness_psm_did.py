"""Step 5: (A) propensity-score matching, (B) robustness of Analysis 1, (C) difference-in-differences
on Venice's 2025 short-let regulation (historic centre treated, mainland Mestre/Marghera control)."""
import pandas as pd, numpy as np, warnings; warnings.filterwarnings("ignore")
src = open("03_value_analysis.py").read()
exec(src.split("# ---------- sample & outcomes ----------")[0])          # flags on d (Sep 2026)
out=[]; p=lambda *a: out.append(" ".join(map(str,a)))
HIST_EXCL=['Lido','Alberoni','Malamocco','Pellestrina','San Pietro in Volta','Murano','Burano','Mazzorbo','Torcello',"Sant'Erasmo",'Vignole','Giudecca','Sacca Fisola']
def prep(d):
    s = d[(d.number_of_reviews_ltm>0) & d.room_type.isin(['Entire home/apt','Private room'])].copy()
    s['bathrooms'] = s.bathrooms_text.astype(str).str.extract(r'([\d.]+)')[0].astype(float).fillna(0.5)
    s = s[s.estimated_revenue_l365d.notna()]
    s['rev']=s.estimated_revenue_l365d; s['nights']=s.estimated_occupancy_l365d; s['rating']=s.review_scores_rating
    for c in ['accommodates','bedrooms']: s[c]=s[c].fillna(s[c].median())
    s['entire']=s.room_type.eq('Entire home/apt').astype(float)
    s['host_years']=pd.to_numeric(s.get('hosts_time_as_host_years'), errors='coerce')  # host_since is empty in this release
    s['host_years']=s.host_years.fillna(s.host_years.median())
    s['min_n']=s.minimum_nights.clip(upper=60).fillna(1)
    return s
def ols(y, X):
    m = ~np.isnan(y) & ~np.isnan(X).any(1); y, X = y[m], X[m]
    b,*_ = np.linalg.lstsq(X,y,rcond=None); e=y-X@b; n,k=X.shape
    XtXi=np.linalg.pinv(X.T@X); V=XtXi@(X.T*e**2)@X@XtXi*n/(n-k)
    return b, np.sqrt(np.diag(V)), n
def reg(s, flag, extra=[]):
    nb = pd.get_dummies(s.neighbourhood_cleansed, drop_first=True).astype(float).values
    X = np.column_stack([np.ones(len(s)), s[flag].astype(float), s.entire, s.accommodates, s.bedrooms, s.bathrooms] + [s[c].astype(float) for c in extra] + [nb])
    r={}
    for y in ['rating','nights','rev']:
        b,se,n = ols(s[y].values.astype(float), X); r[y]=(b[1], b[1]/se[1])
    return r, n
s = prep(d)

# ---------- (A) propensity score matching ----------
p("="*72); p("(A) PROPENSITY-SCORE MATCHING (Causality Tools 3, slide 11)")
p("Step 1: logit P(problem=1 | room type, guests, bedrooms, bathrooms, neighbourhood) -> propensity score")
nb = pd.get_dummies(s.neighbourhood_cleansed, drop_first=True).astype(float).values
X = np.column_stack([np.ones(len(s)), s.entire, s.accommodates, s.bedrooms, s.bathrooms, nb]); y = s.P.astype(float).values
beta = np.zeros(X.shape[1])
for _ in range(50):                                   # logit by Newton-Raphson (IRLS)
    mu = 1/(1+np.exp(-X@beta)); W = mu*(1-mu)+1e-9
    beta += np.linalg.pinv(X.T@(X*W[:,None]) + 1e-6*np.eye(X.shape[1]))@(X.T@(y-mu))
s['ps'] = 1/(1+np.exp(-X@beta))
p("Step 2: pair each problem listing with the normal listing with the closest score (caliper 0.01, with replacement)")
T, C = s[s.P], s[~s.P]
cps = C.ps.values; idx = np.abs(T.ps.values[:,None]-cps[None,:]).argmin(1)
ok = np.abs(T.ps.values-cps[idx]) <= 0.01
pairs = pd.DataFrame({'t':T.index[ok], 'c':C.index[idx[ok]]})
p(f"  matched {ok.sum():,} of {len(T):,} problem listings")
for c in ['rating','nights','rev']:
    dif = s.loc[pairs.t,c].values - s.loc[pairs.c,c].values
    p(f"  ATT {c:7s}: {np.nanmean(dif):>9.2f}  (se {np.nanstd(dif)/np.sqrt(len(dif)):.2f})")
bal = pd.DataFrame({'treated':s.loc[pairs.t,['accommodates','bedrooms','bathrooms','entire']].mean().values,
                    'matched control':s.loc[pairs.c,['accommodates','bedrooms','bathrooms','entire']].mean().values,
                    'all normal':C[['accommodates','bedrooms','bathrooms','entire']].mean().values},
                   index=['accommodates','bedrooms','bathrooms','entire']).round(2)
p("  Balance check (means):\n" + bal.to_string())

# ---------- (B) robustness ----------
p("\n"+"="*72); p("(B) ROBUSTNESS: does the negative sign survive other choices? (b, t)")
def line(lbl, r, n): p(f"  {lbl:52s} n={n:5d} | rating {r['rating'][0]:+.2f} ({r['rating'][1]:.1f}) | nights {r['nights'][0]:+6.1f} ({r['nights'][1]:.1f}) | rev {r['rev'][0]:+8.0f} ({r['rev'][1]:.1f})")
line("1 Baseline (Sep 2026)", *reg(s,'P'))
s2 = s.copy(); s2['P2'] = (s2.calculated_host_listings_count>=10) | s2.f_bldg | s2.f_cin
line("2 Big host = 10+ listings instead of 21+", *reg(s2,'P2'))
line("3 Entire homes only", *reg(s[s.entire==1],'P'))
line("4 Extra controls: host experience, minimum nights", *reg(s,'P',['host_years','min_n']))
hist = s.neighbourhood_group_cleansed.eq('Isole') & ~s.neighbourhood_cleansed.isin(HIST_EXCL)
line("5 Historic centre only", *reg(s[hist],'P'))
d7 = pd.read_csv("data2/listings.csv.gz", low_memory=False)
lic=d7.license.fillna('').astype(str).str.strip(); d7['cin']=lic.where(lic.str.match(r'^IT\d{6}[A-Z]'))
g7=d7.dropna(subset=['cin']).groupby('cin')
sp=g7[['latitude','longitude']].apply(lambda x:max((x.latitude.max()-x.latitude.min())*111000,(x.longitude.max()-x.longitude.min())*76600))
bad=set(g7.size()[(g7.size()>=2)&((g7.host_id.nunique()>1)|(sp>200))].index)
d7['cell']=d7.latitude.round(4).astype(str)+'_'+d7.longitude.round(4).astype(str)
e7=d7.room_type.eq('Entire home/apt'); cl7=d7[e7].groupby(['host_id','cell']).id.transform('size')
d7['f_bldg']=False; d7.loc[cl7.index,'f_bldg']=cl7>=3
d7['P']=(d7.calculated_host_listings_count>=21)|d7.f_bldg|d7.cin.isin(bad)
line("6 Other snapshot (Jul 2026)", *reg(prep(d7),'P'))

# ---------- (C) difference-in-differences ----------
p("\n"+"="*72); p("(C) DIFFERENCE-IN-DIFFERENCES: Venice's 2025 short-let regulation")
p("Event: new city regulation for tourist lets in the historic centre (120-day declaration / 'premium' SCIA,")
p("moratorium on new tourist lets in the centre until 31 Dec 2026), in force from spring 2025.")
p("Treated: historic centre. Control: mainland Mestre/Marghera (rule does not apply).")
p("Outcome: NEW listings entering per quarter (quarter of a listing's first review) - entry is what a moratorium should stop.")
L = pd.concat([pd.read_csv(f, low_memory=False, usecols=['id','neighbourhood_group_cleansed','neighbourhood_cleansed','first_review','room_type'])
               for f in ["data1/listings.csv.gz","data2/listings.csv.gz","data3/listings.csv.gz","data4/listings (1).csv.gz"]]).drop_duplicates('id')
L = L[L.room_type.eq('Entire home/apt') & L.first_review.notna()]
L['grp'] = np.where(L.neighbourhood_group_cleansed.eq('Terraferma'),'mainland',
           np.where(~L.neighbourhood_cleansed.isin(HIST_EXCL),'centre','other'))
L = L[L.grp!='other']; L['q'] = pd.to_datetime(L.first_review).dt.to_period('Q')
q = L[(L.q>=pd.Period('2023Q1'))&(L.q<=pd.Period('2026Q2'))].groupby(['q','grp']).size().unstack().fillna(0)
p("New entire-home listings per quarter (only listings still present Dec 2025-Sep 2026):"); p(q.astype(int).to_string())
post = q.index >= pd.Period('2025Q2')
lq = np.log(q+1)
did = (lq.centre[post].mean()-lq.centre[~post].mean()) - (lq.mainland[post].mean()-lq.mainland[~post].mean())
p(f"\nDiD on log(new listings): centre change minus mainland change = {did:+.2f}  (≈ {100*(np.exp(did)-1):+.0f}% for the centre relative to trend)")
# regression version with quarter FE, clustered-free simple
long = lq.stack().rename('y').reset_index(); long['treat']=(long.grp=='centre').astype(float)
long['post']=(long.q>=pd.Period('2025Q2')).astype(float); qd=pd.get_dummies(long.q.astype(str),drop_first=True).astype(float).values
Xd=np.column_stack([np.ones(len(long)),long.treat,long.treat*long.post,qd]); b,se,n=ols(long.y.values,Xd)
p(f"Regression y = a + b1*centre + b2*(centre x post) + quarter FE: b2 = {b[2]:+.2f} (t {b[2]/se[2]:.1f}, n={n})")
pre = q.index < pd.Period('2025Q2')
tr = np.polyfit(np.arange(pre.sum()), (lq.centre-lq.mainland)[pre].values, 1)[0]
p(f"Parallel-trend check: pre-period slope of (centre - mainland) gap = {tr:+.3f} per quarter (close to 0 = OK)")
# detrended DiD: allow each group its own linear trend
long['t']=long.q.apply(lambda x:(x-pd.Period('2023Q1')).n).astype(float)
Xt=np.column_stack([Xd, long.treat*long.t]); b2,se2,n2=ols(long.y.values,Xt)
p(f"DiD allowing a separate linear trend for the centre: b2 = {b2[2]:+.2f} (t {b2[2]/se2[2]:.1f})")
p("VERDICT: the pre-trend is NOT flat (centre was already losing ground before 2025), so condition 3 of the professor's")
p("DiD checklist (same trend) fails; once the trend is allowed for, the estimate changes. Not credible causal evidence.")
p("Caveat: listings that exited before Dec 2025 are not in our data (survivorship) - affects older cohorts in both areas.")
txt="\n".join(out); print(txt); open("05_output.txt","w").write(txt)
