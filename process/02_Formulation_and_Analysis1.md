# Venice project: Problem formulation (agreed 14 Dec) + Analysis 1 results

## Document 1: Web of symptoms (undesired outcome: residents/city see Airbnb as harming Venice)
A Housing pressure: rising rents/shortage; family homes converted; flats kept empty, absentee landlords
B Professional supply: STRs dominate historic city; 77% entire homes, 71% multi-listing hosts; outside investors; non-hotel accommodation 126→3,200; whole buildings converted (H2); homes open 300+ days (H4)
C Rules bent: 35% entire homes above 120-night cap (H3); shared licence codes (H1)
D Hidden supply behaviour: seasonal switching (H5); ghost listings (H6)
E Resident reaction: population 175k→<50k, mainland stable; "houses not checkpoints"; "fee won't fix it"
OUT (outside CEO perimeter): crowding at same places; kept aside: day-trippers 80–90%, decline before Airbnb

## Document 2: Alternative formulations (one per cause)
F1 Income gap (tourists pay more than residents) · F2 Professionalisation · F3 Weak enforcement/loopholes · F4 Airbnb's own design (ranking/fees reward pro listings) · F5 Spatial concentration · F6 Scapegoat/accelerator of older decline
MAIN: F2+F3: "the problem is WHICH listings, not how many". F4 = lever for solutions.
Feedback phase: resident voices taken from research sources (Trancoso 2018, Choi 2024, CNN 2025, Bertocchi 2020 questionnaires).

## Analysis 1: controls + matching (script: group project/03_value_analysis.py)
Problem listing = host 21+ OR whole-building cluster OR suspicious shared licence (structural, not outcome-based)
Active listings 6,896; problem 1,636 (24%); they earn 23% of estimated revenue
| | Raw | Regression w/ controls | Matching (ATT) |
|---|---|---|---|
| Rating | 4.67 vs 4.78 | −0.11 (t −11) | −0.10 |
| Nights/yr | 93 vs 125 | −33 (t −14) | −33 |
| Revenue €/yr | 29.9k vs 30.9k | −4.9k (t −4.8) | −4.7k |
Result: compared like-for-like, problem listings bring LESS value: lower guest ratings, fewer nights, less revenue.
By type: big hosts (21+) drive the rating gap; suspicious licences have the biggest revenue gap; whole buildings: no rating difference.
Caveats: still correlation (unobservables); occupancy/revenue are Inside Airbnb estimates based on reviews (if pro-host guests review less, their nights are underestimated); one snapshot.
