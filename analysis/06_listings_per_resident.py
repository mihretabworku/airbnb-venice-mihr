"""Additional data: residents per area (Comune di Venezia, anagrafe 2015 & 2025) merged with Inside Airbnb (Sep 2026).
Source: Comune di Venezia, 'Variazione della popolazione residente 2015-2025' (answer to council question n.895)."""
import pandas as pd, numpy as np
pop = pd.DataFrame([
 ["Q1 San Marco-Castello-S.Elena-Cannaregio", 33306, 28512],
 ["Q2 Dorsoduro-S.Polo-S.Croce-Giudecca",     22283, 19113],
 ["Q3 Lido-Malamocco-Alberoni",               16709, 15346],
 ["Q4 Pellestrina-S.Pietro in Volta",          3864,  3337],
 ["Q5 Murano-S.Erasmo",                        5142,  4545],
 ["Q6 Burano-Mazzorbo-Torcello",               2799,  2310],
 ["Mainland (quartieri 8-13)", 23800+38179+50100+15002+23842+28326, 22760+36877+50739+15347+23903+28506],
], columns=["area","pop2015","pop2025"])
Q = {"Q1 San Marco-Castello-S.Elena-Cannaregio":["San Marco","Castello","Sant'Elena","Cannaregio"],
     "Q2 Dorsoduro-S.Polo-S.Croce-Giudecca":["Dorsoduro","San Polo","Santa Croce","Giudecca","Sacca Fisola","Tronchetto","Isola San Giorgio","Sacca San Biagio"],
     "Q3 Lido-Malamocco-Alberoni":["Lido","Malamocco","Alberoni","Santa Maria del Mare"],
     "Q4 Pellestrina-S.Pietro in Volta":["Pellestrina","San Pietro in Volta"],
     "Q5 Murano-S.Erasmo":["Murano","Sant'Erasmo","Vignole","Lazzaretto Nuovo","Isola San Michele"],
     "Q6 Burano-Mazzorbo-Torcello":["Burano","Mazzorbo","Mazzorbetto","Torcello","Isola San Francesco del Deserto"]}
inv = {n:a for a,ns in Q.items() for n in ns}
d = pd.read_csv("data1/listings.csv.gz", low_memory=False)
d['area'] = np.where(d.neighbourhood_group_cleansed.eq('Terraferma'), 'Mainland (quartieri 8-13)', d.neighbourhood_cleansed.map(inv))
unmapped = d.area.isna().sum()
d['entire'] = d.room_type.eq('Entire home/apt'); d['active'] = d.number_of_reviews_ltm>0
d['big'] = d.calculated_host_listings_count>=21
g = d.dropna(subset=['area']).groupby('area').agg(listings=('id','size'), entire_active=('id', lambda s: (d.loc[s.index,'entire'] & d.loc[s.index,'active']).sum()),
        big_host=('big','sum'))
t = pop.set_index('area').join(g)
t['pop_change_%'] = (100*(t.pop2025/t.pop2015-1)).round(1)
t['listings_per_1000_res'] = (1000*t.listings/t.pop2025).round(0)
t['active_entire_per_1000_res'] = (1000*t.entire_active/t.pop2025).round(0)
t['big_host_share_%'] = (100*t.big_host/t.listings).round(0)
out = ["ADDITIONAL DATA: Airbnb listings per 1,000 residents by area (listings Sep 2026; residents 2025)",
       t[['pop2015','pop2025','pop_change_%','listings','listings_per_1000_res','active_entire_per_1000_res','big_host_share_%']].to_string(),
       f"\n(unmapped small-island listings: {unmapped})"]
c = np.corrcoef(t['listings_per_1000_res'], t['pop_change_%'])[0,1]
out.append(f"Correlation across the 7 areas: listings per 1,000 residents vs population change 2015-25 = {c:.2f}")
out.append("Descriptive only (7 areas): consistent with research (Garcia-Lopez et al. 2020) that harm concentrates where listings concentrate; NOT causal.")
txt="\n".join(out); print(txt); open("06_output.txt","w").write(txt)
