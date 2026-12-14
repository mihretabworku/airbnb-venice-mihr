"""Venice: hidden-symptom checks on Inside Airbnb data (4 snapshots)."""
import pandas as pd, numpy as np, glob
snap = {"2025-12": "data4/listings (1).csv.gz", "2026-03": "data3/listings.csv.gz",
        "2026-07": "data2/listings.csv.gz", "2026-09": "data1/listings.csv.gz"}
out = []
def p(s=""): out.append(str(s))

# ---------- latest snapshot ----------
d = pd.read_csv(snap["2026-09"], low_memory=False)
d['area'] = np.where(d.neighbourhood_group_cleansed.eq('Isole') & ~d.neighbourhood_cleansed.isin(
    ['Lido','Alberoni','Malamocco','Pellestrina','San Pietro in Volta','Murano','Burano','Mazzorbo','Torcello','Sant\'Erasmo','Vignole','Giudecca','Sacca Fisola']),
    'Historic centre', np.where(d.neighbourhood_group_cleansed.eq('Isole'), 'Other islands (Lido, Giudecca, Murano...)', 'Mainland (Terraferma)'))
active = d[d.number_of_reviews_ltm > 0]
p(f"LATEST SNAPSHOT 2026-09: {len(d):,} listings | active (>=1 review last 12m): {len(active):,} ({len(active)/len(d):.0%})")
p("\nListings by area:\n" + d.area.value_counts().to_string())
p("\nRoom type share:\n" + d.room_type.value_counts(normalize=True).round(3).to_string())

# 1. Licence (CIN)
lic = d.license.fillna('').astype(str).str.strip()
cin = lic.str.match(r'^IT\d{6}[A-Z]')
p("\n[1] LICENCE / CIN")
p(f"  no licence shown: {(lic=='').sum():,} ({(lic=='').mean():.1%})")
p(f"  'applied for CIN' / pending: {lic.str.contains('applied', case=False).sum():,}")
p(f"  exempt: {lic.str.contains('exempt', case=False).sum():,}")
p(f"  valid-looking CIN: {cin.sum():,}")
dup = lic[cin].value_counts()
p(f"  CIN codes used on 2+ listings: {(dup>1).sum():,} codes covering {dup[dup>1].sum():,} listings (max {dup.max()} listings on one code)")

# 2. 120-day rule
e = d[d.room_type.eq('Entire home/apt')]
over = e.estimated_occupancy_l365d > 120
p("\n[2] 120-NIGHT CAP (entire homes)")
p(f"  entire homes with estimated occupancy >120 nights: {over.sum():,} of {len(e):,} ({over.mean():.0%})")
p(f"  entire homes available 300+ days in next year: {(e.availability_365>=300).sum():,} ({(e.availability_365>=300).mean():.0%})")

# 3. Host location
hl = d.host_location.fillna('unknown')
in_ven = hl.str.contains('Venice|Venezia|Mestre|Lido', case=False)
p("\n[3] HOST LOCATION")
p(f"  host says Venice area: {in_ven.mean():.0%} | elsewhere: {(~in_ven & (hl!='unknown')).mean():.0%} | unknown: {(hl=='unknown').mean():.0%}")
abroad = ~hl.str.contains('Italy|Italia|unknown', case=False)
p(f"  host located outside Italy: {abroad.sum():,} listings ({abroad.mean():.1%})")

# 4. Concentration
p("\n[4] HOST CONCENTRATION")
d['host_size'] = pd.cut(d.calculated_host_listings_count, [0,1,2,5,20,10_000], labels=['1','2','3-5','6-20','21+'])
p("  share of listings by host size:\n" + d.host_size.value_counts(normalize=True).sort_index().round(3).to_string())
top = d.groupby('host_id').size().sort_values(ascending=False)
p(f"  hosts: {len(top):,} | top 10 hosts control {top.head(10).sum()/len(d):.1%} of listings | top 1% of hosts control {top.head(max(1,len(top)//100)).sum()/len(d):.1%}")
rev = d.groupby('host_size', observed=True).estimated_revenue_l365d.sum()
p("  share of estimated revenue by host size:\n" + (rev/rev.sum()).round(3).to_string())

# 5. Same-building clusters (same host, listings within ~30 m)
d['cell'] = (d.latitude.round(4)).astype(str) + '_' + (d.longitude.round(4)).astype(str)  # ~10-20m grid
cl = d.groupby(['host_id','cell']).size()
p("\n[5] 'WHOLE BUILDING' CLUSTERS (same host, same ~15m spot)")
p(f"  host-spots with 3+ listings: {(cl>=3).sum():,} covering {cl[cl>=3].sum():,} listings")

# 6. Ghost listings
p("\n[6] GHOST / INACTIVE LISTINGS")
ghost = d.number_of_reviews_ltm.eq(0)
p(f"  no review in last 12 months: {ghost.sum():,} ({ghost.mean():.0%}); of these never reviewed: {(d.number_of_reviews.eq(0)).sum():,}")

# 7. Trend across snapshots
p("\n[7] TREND ACROSS SNAPSHOTS")
rows = []; ids = {}
for k, f in snap.items():
    x = pd.read_csv(f, low_memory=False, usecols=['id','room_type','calculated_host_listings_count','number_of_reviews_ltm','host_id'])
    ids[k] = set(x.id)
    rows.append(dict(snapshot=k, listings=len(x), entire_home=round(x.room_type.eq('Entire home/apt').mean(),3),
                     multi_host_share=round((x.calculated_host_listings_count>1).mean(),3),
                     host_21plus_share=round((x.calculated_host_listings_count>20).mean(),3), hosts=x.host_id.nunique()))
p(pd.DataFrame(rows).to_string(index=False))
ks = list(snap)
for a, b in zip(ks, ks[1:]):
    p(f"  {a} -> {b}: new listings {len(ids[b]-ids[a]):,}, disappeared {len(ids[a]-ids[b]):,}")

txt = "\n".join(out); print(txt); open("01_hidden_symptoms_output.txt","w").write(txt)
