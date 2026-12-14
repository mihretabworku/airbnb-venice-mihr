"""Sanity checks for symptoms #28 (shared CIN) and #30 (same-host clusters)."""
import pandas as pd, numpy as np
d = pd.read_csv("data1/listings.csv.gz", low_memory=False)
out=[]; p=out.append
lic = d.license.fillna('').astype(str).str.strip()
d['cin'] = lic.where(lic.str.match(r'^IT\d{6}[A-Z]'))
g = d.dropna(subset=['cin']).groupby('cin')
summ = g.agg(n=('id','size'), hosts=('host_id','nunique'),
             room_types=('room_type', lambda s: '/'.join(sorted(s.unique()))),
             spread_m=('latitude', lambda s: (s.max()-s.min())*111000),
             spread_lon_m=('longitude', lambda s: (s.max()-s.min())*111000*0.69),
             sum_beds=('accommodates','sum'))
shared = summ[summ.n>=2].copy()
shared['max_spread_m'] = shared[['spread_m','spread_lon_m']].max(axis=1).round(0)
# Innocent pattern: same host, private rooms or same spot (<=50 m) -> one flat split into rooms/listed twice
shared['pattern'] = np.select(
  [shared.hosts>1, shared.max_spread_m>200, shared.room_types.str.contains('Private'), shared.max_spread_m<=50],
  ['different hosts share one code', 'same host, listings >200 m apart', 'same host, includes private rooms (rooms of one flat?)', 'same host, same spot (same flat/building)'],
  'same host, 50-200 m apart')
p(f"[#28] CIN codes on 2+ listings: {len(shared)} codes, {shared.n.sum()} listings")
p("Pattern breakdown (codes / listings):")
p(shared.groupby('pattern').agg(codes=('n','size'), listings=('n','sum')).sort_values('listings',ascending=False).to_string())
p("\nTop 8 most-shared codes:")
p(shared.sort_values('n',ascending=False).head(8)[['n','hosts','room_types','max_spread_m','pattern']].to_string())
# examples to inspect manually
ex = shared[shared.pattern.isin(['different hosts share one code','same host, listings >200 m apart'])].sort_values('n',ascending=False).head(3).index
p("\nExamples to open on Airbnb by hand:")
for c in ex:
    sub=d[d.cin==c][['listing_url','host_name','room_type','neighbourhood_cleansed','name']].head(4)
    p(f"  CIN {c}:"); p(sub.to_string(index=False))

# ---- #30 clusters ----
d['cell'] = d.latitude.round(4).astype(str)+'_'+d.longitude.round(4).astype(str)
cl = d.groupby(['host_id','cell']).agg(n=('id','size'), host=('host_name','first'),
        hostsize=('calculated_host_listings_count','first'),
        names=('name', lambda s: ' | '.join(s.astype(str).str[:35].head(3))),
        rooms=('room_type', lambda s: '/'.join(sorted(s.unique()))),
        area=('neighbourhood_cleansed','first'))
big = cl[cl.n>=3]
p(f"\n[#30] same host, 3+ listings in same ~15 m cell: {len(big)} spots, {big.n.sum()} listings")
p("By room type:\n" + big.groupby('rooms').n.agg(['size','sum']).to_string())
p("Host size of these clusters (listings of the host overall):\n" + pd.cut(big.hostsize,[0,5,20,10000],labels=['<=5','6-20','21+']).value_counts().to_string())
p("\nLargest 8 clusters:")
p(big.sort_values('n',ascending=False).head(8)[['n','host','hostsize','rooms','area','names']].to_string())
txt="\n".join(map(str,out)); print(txt); open("02_check_output.txt","w").write(txt)
