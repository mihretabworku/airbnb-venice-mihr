"""Solution scenarios: how many listings each policy removes, and how much revenue Airbnb risks.
Uses flags from 03_value_analysis.py. Revenue at risk = estimated revenue of removed listings.
Absorption: share of that demand that moves to remaining listings (guests still come to Venice)."""
import pandas as pd, numpy as np
exec(open("03_value_analysis.py").read().split("# ---------- sample & outcomes ----------")[0])  # reuse flags
d['rev'] = d.estimated_revenue_l365d.fillna(0)
d['active'] = d.number_of_reviews_ltm > 0
hist = d.neighbourhood_group_cleansed.eq('Isole') & ~d.neighbourhood_cleansed.isin(
    ['Lido','Alberoni','Malamocco','Pellestrina','San Pietro in Volta','Murano','Burano','Mazzorbo','Torcello',"Sant'Erasmo",'Vignole','Giudecca','Sacca Fisola'])
lic = d.license.fillna('').astype(str).str.strip()
ent = d.room_type.eq('Entire home/apt')
# host rank of each listing (keep first 5 per host in historic centre)
d['rank_in_hist'] = d[hist].groupby('host_id').cumcount()+1
S = {
 "S1 Verify licences (remove no/suspicious licence)": (lic.eq('') | d.f_cin),
 "S2 Ghost clean-up (no review in 12 months)": ~d.active,
 "S3 Cap: max 5 listings per host in historic centre": hist & (d.rank_in_hist>5),
 "S4 Whole buildings in historic centre": hist & d.f_bldg,
 "S1+S2+S3 combined": (lic.eq('') | d.f_cin) | ~d.active | (hist & (d.rank_in_hist>5)),
}
tot_n, tot_rev, hist_n = len(d), d.rev.sum(), hist.sum()
rows=[]
for k,m in S.items():
    rows.append([k, m.sum(), m.mean(), (m&hist).sum()/hist_n, d.loc[m,'rev'].sum()/tot_rev,
                 d.loc[m & d.active,'review_scores_rating'].mean()])
t = pd.DataFrame(rows, columns=['policy','listings_removed','share_all','share_hist_centre','revenue_at_risk','avg_rating_removed'])
out = ["SOLUTION SCENARIOS (Sep 2026 snapshot, 8,844 listings)", t.round(3).to_string(index=False),
       f"\nAverage rating of listings kept (all active): {d.loc[d.active,'review_scores_rating'].mean():.2f}",
       "\nNet revenue loss under absorption (share of displaced demand rebooked on remaining Airbnb listings):"]
for k,m in S.items():
    r = d.loc[m,'rev'].sum()/tot_rev
    out.append(f"  {k[:45]:45s}  0%: -{r:.1%} | 50%: -{r*0.5:.1%} | 80%: -{r*0.2:.1%}")
# 120-night cap on entire homes in historic centre (keeps listings, cuts nights)
e = d[ent & hist & d.active].copy()
over = (e.estimated_occupancy_l365d - 120).clip(lower=0)
share_lost = (e.rev * over/e.estimated_occupancy_l365d.replace(0,np.nan)).sum()/tot_rev
out.append(f"\nS5 Enforce 120-night cap on entire homes in historic centre: {(over>0).sum():,} homes affected, revenue at risk {share_lost:.1%} (before absorption)")
txt="\n".join(out); print(txt); open("04_scenarios_output.txt","w").write(txt)
