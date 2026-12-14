# Airbnb in Venice: Group project master document
Course: Data-driven strategy and technology analysis (Prof. Rullani) · Presentation: last class (16 Dec 2026)
Last updated: 14 Dec 2026. This document holds every phase; the slides are built from it.

---
## 0. The CEO's question
"We want to reduce the number of short-let listings in Venice to be better perceived by the Municipality and inhabitants, without diminishing Airbnb's value proposition. How?"
- Constraint A: fewer short-let listings (perception, city relationship)
- Constraint B: keep the value proposition (guests, hosts, revenue)
- Undesired outcome (Y): residents and the city see Airbnb as harming Venice
- Context: ~80,000 visitors/day vs a 52,111 optimum (Bertocchi et al., 2020); historic-centre residents < 50,000

## 1. Process (Baer, Dirks & Nickerson, 2012)
Framing (symptoms, no causes) → Formulating (causes = alternative formulations, no solutions) → Feedback → Analytics → Solution
Rules: individual work then Nominal Group Technique · unanimity on wording · relevance = perimeter of the CEO's request · success = comprehensiveness

## 2. FRAMING: web of symptoms (Document 1)
**In the web:**
- **A Housing pressure:** rising rents and housing shortage; family homes converted; flats kept empty; absentee landlords
- **B Professional supply:** STRs = ~88% of facilities and ~51% of tourist beds in the historic city; 77% entire homes; 71% of listings belong to multi-listing hosts; outside investors; non-hotel accommodation 126 (2000) → 3,200 (2016); whole buildings converted (H2); entire homes open 300+ days (H4)
- **C Rules bent or unverifiable:** 38% of entire homes in the historic centre estimated above 120 nights/year, legal only if registered under the city's 'premium' regime, which public data cannot verify (H3); licence codes shared by different hosts or flats >200 m apart (H1)
- **D Hidden supply behaviour:** seasonal switching (−1,244 listings Dec→Mar, +1,248 Mar→Jul) (H5); 18% ghost listings, no review in 12 months (H6)
- **E Resident reaction:** population 175k (1951) → <50k (2022), mainland stable ~180k; "houses, not checkpoints"; "the access fee won't fix it"

Links (correlation, not causes): B and C move together (pro, all-year homes are the ones above the cap) → alongside A → alongside E. D changes how big B looks.

**Out of the perimeter (kept aside):** crowding in the same places at the same time; day-trippers = 80–90% of visitors; decline began before Airbnb (Staiff ~2000)

**Hidden symptoms (found only in the data):**
| # | Symptom | Number | Status |
|---|---|---|---|
| H1 | Licence codes shared by different hosts / flats >200 m apart | ~225 codes, ~800 listings | Checked in data; innocent cases (rooms of one guesthouse) excluded |
| H2 | Whole buildings run as tourist flats by one host | ~100 buildings, ~380 entire homes | Checked |
| H3 | Entire homes in the historic centre above 120 nights/year | 1,896 of 5,043 (38%) | Inside Airbnb estimate. NOT automatically illegal: since 2025 Venice allows >120 days in the centre under a 'premium' SCIA registration (see §9). The rule does not apply to Mestre/Marghera |
| H4 | Entire homes open 300+ days | ~2,100 (31%) | — |
| H5 | Seasonal switching | ±1,250 listings | — |
| H6 | Ghost listings | 1,601 (18%) | — |
| H7 | Big hosts (21+) growing | 11.8% → 13.4% in 9 months | — |
| H8 | Official counts vs Airbnb outside centre | ~2,770 vs 49 (2022) | Categories may differ |
| H9 | Host location unknown | 28% | — |

Sources: Trancoso (2018); Bertocchi et al. (2020); Choi et al. (2024); CNN (2025); Staiff (~2000); Inside Airbnb Venice Dec 2025, Mar 2026, Jul 2026, Sep 2026.

## 3. FORMULATING: alternative formulations (Document 2)
| | Cause → "the problem is…" | Explains | Airbnb controls | Data can test |
|---|---|---|---|---|
| F1 | Income gap: tourists pay more, with less hassle, than residents | A, B, E | ✗ | ~ |
| **F2** | **Professionalisation: Airbnb as a channel for real-estate operators** | B | ✓ | ✓ |
| **F3** | **Weak enforcement: licences and the 120-day rule cannot be checked from outside** | C | ✓ | ✓ |
| F4 | Airbnb's own design: ranking, fees and rewards favour pro listings | B, C, D | ✓ | ~ |
| F5 | Concentration: the problem is where, not how many | A, E | ~ | ✓ |
| F6 | Scapegoat/accelerator of an older decline | E | ✗ | ~ |
All six relevant; together they cover the whole web (comprehensiveness).
**Chosen: F2 + F3 → "the problem is WHICH listings, not how many."** F4 = lever for the solution. F1, F5, F6 shown as considered alternatives.

## 4. FEEDBACK
No time for interviews. Residents' and stakeholders' views taken from research sources: Trancoso 2018 (turnstile protest: "houses, not checkpoints"), Choi 2024 (resident near Rialto; "houses inhabited by families, stores reopen"), CNN 2025 (Venetian founder of Fairbnb), Bertocchi 2020 (resident and tourist questionnaires). Present this honestly as "feedback via secondary sources".

## 5. ANALYTICS
### 5.1 Translation into data
- **Problem listing (X = 1)** if: host with 21+ listings OR whole-building operation OR suspicious shared licence code. Defined by structure, not by bookings (otherwise circular).
- **Value (Y):** guest rating (review_scores_rating) · nights booked per year (estimated_occupancy_l365d) · revenue per year (estimated_revenue_l365d)
- **Sample:** active listings (≥1 review in last 12 months), entire homes + private rooms, with price: 6,896 listings (Sep 2026 snapshot)

### 5.2 Tools from class: what we used
**(a) Regression with controls (Causality Tools 2, slides 8–9)**
Y = α + βX + γZ + e
- Y = rating / nights / revenue; X = problem-listing dummy; Z = room type, guests, bedrooms, bathrooms, neighbourhood fixed effects
- β = difference between problem and comparable normal listings; robust (HC1) standard errors
- Professor's caveat: Z must contain the main alternative explanations; unobservables remain

**(b) Matching (Causality Tools 3, slides 7–11)**
- Each problem listing (treated) paired with the most similar normal listing (control): exact on neighbourhood + room type, nearest neighbour on guests, bedrooms, bathrooms, location (standardised)
- Average difference = ATT (effect on the treated)
- Propensity-score version (his slide 11): DONE 14 Dec, see §10.

**Not used at first and why:** difference-in-differences (no clean event in our 4 snapshots; ATTEMPTED 14 Dec with the 2025 city regulation, see §10) · regression discontinuity (no threshold that assigns treatment in our question) · Heckman (sample selection is not the core issue) · IV (no credible instrument). Tool: Python (professor suggested Stata).

### 5.3 Results (script 03_value_analysis.py)
Problem listings: 1,636 of 6,896 active (24%), earning 23% of estimated revenue
| | Raw (problem vs normal) | Regression β | Matching ATT |
|---|---|---|---|
| Rating | 4.67 vs 4.78 | −0.11 (t −11.1) | −0.10 |
| Nights/year | 93 vs 125 | −33 (t −13.6) | −33 |
| Revenue €/year | 29,881 vs 30,897 | −4,886 (t −4.8) | −4,653 |
By type (regression): big hosts 21+: rating −0.13, nights −40, revenue −3.4k · whole buildings: rating 0.00, nights −14, revenue −1.0k (n.s.) · suspicious licence: rating −0.08, nights −22, revenue −8.4k
**Finding:** compared like with like, problem listings bring LESS value: lower ratings, fewer bookings, less revenue.
**Limits:** still correlation (unobservables); occupancy and revenue are Inside Airbnb estimates based on reviews (if pro-host guests review less, their nights are underestimated); one snapshot.

## 6. SOLUTION
### 6.1 Policy scenarios (script 04_scenarios.py; Sep 2026, 8,844 listings)
| Policy | Listings removed | Revenue at risk (gross) | Net loss if 50% / 80% rebook on Airbnb |
|---|---|---|---|
| S1 Verify licences (no or suspicious licence) | 1,543 (17%) | 9.6% | 4.8% / 1.9% |
| S2 Remove ghost listings | 1,601 (18%) | 0% | 0% |
| S3 Max 5 listings per host in historic centre | 1,533 (17%; 25% of centre) | 20.3% | 10.1% / 4.1% |
| S4 Whole buildings in centre | 245 (3%) | 3.8% | 1.9% / 0.8% |
| S1+S2+S3 combined | 3,692 (42%; 46% of centre) | 28.2% | 14.1% / 5.6% |
| S5 Hard 120-night cap, entire homes in centre | 0 removed; 1,896 affected | 23.3% | Not recommended alone |
- Removed listings rate 4.64–4.68 vs 4.75 kept → guest quality improves
- Absorption is plausible: normal listings are booked only ~125 nights/year (spare capacity). Rebooking rates are assumptions.

### 6.2 Recommendation: "remove the wrong listings first"
**Phase 1, now: Clean up** (affordable loss, effectuation)
- Remove ghost listings (S2); verify every licence against the national CIN register (S1)
- Big visible drop in listings, illegal supply out, ~2–5% net revenue lost
**Phase 2: Use Airbnb's own algorithm** (F4; algorithmic control, the "6 Rs": recommending, rating, rewarding)
- Stop rewarding 21+ hosts in the historic centre (ranking, fees); "Venice home-sharing" badge for resident hosts; steer search to Lido and mainland
- Pilot in one sestiere first → measure with difference-in-differences (treated sestiere vs others, before vs after)
**Phase 3: Partner with the city** (network strategy, effectuation: shape the outcome with partners)
- Share data with the Comune; enforce 120 nights jointly; part of fees to a resident-housing fund (cf. Fairbnb model, CNN 2025)
**Value proposition protected:** back to "live like a local", better-rated stock, trust with the city
**Strategy as direction (lecture 3):** the direction is "fewer but better listings"; the phases are the tactics.

### 6.3 Risks
- Leakage: removed hosts move to Booking.com → city gains nothing, Airbnb loses → needs Phase 3
- Correlation, not proven causation; estimates; one snapshot
- Removing ghost listings cuts the count, not the housing shortage
- Next data: Airbnb's real bookings · official CIN register · rents and population by sestiere · a pilot for a true diff-in-diff

---
## 9. REALITY CHECK (done 14 Dec, web sources)
**1. Venice's current rules: corrections to our framing**
- National CIN code mandatory since 1 Jan 2025; Budget Law 2026 lowered the "business" threshold to 2 apartments; external keybox ban; EU short-term rental regulation (2024/1028) fully applicable from 20 May 2026 (Chekin guide, 2026).
- Venice historic centre: two options since 2025. "Basic" = max 120 days/year with an annual declaration; "premium" = no limit, via SCIA with commitments (e.g. in-person check-in). Not applicable to Mestre/Marghera (Holidu, Aug 2026; QuiFinanza). Experimental period until 31 Dec 2026 (Avvenire).
- **Consequence for us:** ">120 nights" is NOT proof of breaking the rules. Say "above 120 nights, legal only if registered under the premium regime, which public data cannot verify". The 120-day rule is a city rule, not a "national cap". S5 (hard 120-night cap) stays not recommended.
- **Consequence for Phase 1:** under the EU regulation and the CIN law, checking registration codes is already expected of platforms. Our Phase 1 must therefore go BEYOND compliance: verify codes against the register proactively and act on suspicious shared codes, and share data with the Comune about who is "basic" vs "premium".

**2. Has Airbnb really done this before? Yes**
- Spain 2025: Airbnb removed ~65,000 listings at the Consumer Ministry's request and agreed to remove listings without a registration code from Aug 2025 (Catalan News; Spanish Consumer Ministry). Spain still fined Airbnb €64M in Dec 2025 for unlicensed listings (AP/Fast Company).
- Airbnb's own statement: listings that show a registration number "are the ones our customers love, leaving us with no significant business impact" (AOL/Independent, 2025). → Real-world support for our finding that removing problem listings costs little value.
- New York, Local Law 18 (Sept 2023): ~15,000 listings disappeared within a week (Inside Airbnb via Amsterdam News); Airbnb sued and lost; effect on housing still unclear (Yahoo/Insider). → Supports our "leakage / perception vs housing" risk, and why Airbnb should act BEFORE a ban (Phase 3).
- Barcelona: Airbnb's "One Host, One Home" policy (Airbnb newsroom) = precedent for our "max listings per host" idea (S3).

**3. Answers ready for objections**
- Hosts: "You are destroying our income." → Phase 1 removes only listings without valid registration or inactive ones; legal resident hosts gain visibility (badge, ranking).
- City: "Cleaning ghost listings is cosmetic." → Agreed, it's only Phase 1; Phases 2–3 target the professional supply in the centre and share data for enforcement.
- CEO: "What does it cost?" → ~42% fewer listings for an estimated 6–14% net revenue loss, and Airbnb's own Spanish experience suggests the loss is small.


## 10. EXTRA ANALYSIS (14 Dec): propensity score, robustness, diff-in-diff
Script: 05_robustness_psm_did.py · output 05_output.txt

**Why these were not done before (honest):** we first prioritised one causal test (controls + matching) to finish the formulation-to-solution chain in time; the propensity score is a refinement of matching that we skipped; a DiD needs an outside event, and we had not yet researched Venice's 2025 regulation, which only came up in the reality check (§9). Doing them now makes the answer much stronger and shows the full course toolbox.

### (A) Propensity-score matching (Causality Tools 3, slide 11)
Step 1: logit model of P(problem listing | room type, guests, bedrooms, bathrooms, neighbourhood) = propensity score
Step 2: each problem listing matched to the normal listing with the closest score (caliper 0.01): 1,622 of 1,636 matched; balance good (guests 3.92 vs 3.79; bedrooms 1.62 vs 1.57; entire 77% vs 78%)
| ATT | Rating | Nights/yr | Revenue €/yr |
|---|---|---|---|
| Propensity score | −0.08 (se 0.01) | −20 (se 3) | −1,862 (se 1,182, NOT significant) |

### (B) Robustness (regression β, t-stat)
| Specification | Rating | Nights | Revenue € |
|---|---|---|---|
| 1 Baseline (Sep 2026) | −0.11 (−11.1) | −33 (−13.6) | −4,886 (−4.8) |
| 2 Big host = 10+ listings | −0.13 (−15.0) | −37 (−16.5) | −6,183 (−6.7) |
| 3 Entire homes only | −0.11 (−11.3) | −37 (−13.9) | −4,496 (−3.7) |
| 4 + host experience, minimum nights | −0.11 (−10.9) | −34 (−13.9) | −5,237 (−5.3) |
| 5 Historic centre only | −0.11 (−11.2) | −35 (−12.8) | −5,660 (−4.6) |
| 6 Other snapshot (Jul 2026) | −0.12 (−11.9) | −32 (−13.2) | −6,505 (−8.5) |
**Verdict:** across 4 methods (regression, nearest-neighbour matching, propensity-score matching, 6 specifications) problem listings ALWAYS have lower ratings and fewer bookings. The revenue gap is negative everywhere but its size is uncertain (−€1.9k to −€6.5k; not significant with the propensity score). Claim: "lower guest ratings and fewer bookings; no evidence they bring more revenue".

### (C) Difference-in-differences: Venice's 2025 regulation (Causality Tools 1–2)
- Event: city regulation for tourist lets in the historic centre (120-day declaration or 'premium' SCIA; moratorium on new tourist lets in the centre until 31 Dec 2026), from spring 2025
- Treated: historic centre; control: mainland Mestre/Marghera (rule not applicable); outcome: new entire-home listings per quarter (2023Q1–2026Q2)
- Simple DiD: −0.38 log points (≈ −31%, t −2.7)
- BUT parallel-trend check fails: the centre was already losing ground before 2025 (gap slope −0.10 per quarter). Allowing a separate trend: +0.21 (t 1.2, not significant)
- **Verdict:** not credible causal evidence. Professor's condition 3 (same trend) fails; also survivorship (we only see listings alive Dec 2025–Sep 2026). We PRESENT this as a lesson: "we tried DiD, checked the assumption, and rejected it." This is exactly why Phase 2 proposes a designed pilot (controlled timing and comparison group) instead of relying on observational events.

## 11. RESEARCH BASE FOR THE SOLUTION (papers that use the course's techniques)
| Paper | Technique (course link) | Finding | Use in our solution |
|---|---|---|---|
| Garcia-López, Jofre-Monseny, Martínez-Mazza & Segú (2020), J. Urban Economics 119 – Barcelona | Panel fixed effects (controls), IV shift-share (2SLS), event study (DiD) | Airbnb raised rents 1.9% and transaction prices 4.6% on average; in the top-decile Airbnb neighbourhoods rents +7%, prices +17% | Causal support for F1/F2: Airbnb does raise housing costs, and the effect concentrates where listings concentrate → target the historic centre first (F5 matters) |
| Koster, van Ommeren & Volkhausen (2021), J. Urban Economics 124 – Los Angeles | Panel regression discontinuity at city borders (RDD) + DiD | Home-sharing ordinances cut listings by 50% but house prices and rents only by ~2% | Cutting listings has a real but modest housing effect → set realistic expectations with the city; combine with other housing measures (Phase 3) |
| Bertocchi, Camatti, Giove & van der Borg (2020), Sustainability 12(2) – Venice | Carrying-capacity optimisation with resident/tourist questionnaires | Optimum 52,111 visitors/day, largest group 22,000 in non-hotel beds; day-trippers ~80% vs 28% optimal | Airbnb is part of the solution: overnight stays are the "right" tourism → protect good overnight supply, cut bad supply |
| Rullani, Beukel & De Angelis (2021), SMJ – anti-counterfeiting (course case) | Mixed methods + regression with controls + DiD on EU directive | Firm prioritises actions by risk (safety) and market | Template: prioritise action by risk to reputation (problem listings) rather than cut everything |
| Pinotti (2016) – Click Day (course case) | Regression discontinuity | Legal status reduces crime | Why we did not use RDD: no threshold assigns "treatment" in our data |
| Spain 2025 (Consumer Ministry; Catalan News; AP) / NYC Local Law 18 (2023) | Real-world natural experiments | Airbnb removed ~65,000 unlicensed Spanish listings; Airbnb: registered listings "are the ones our customers love… no significant business impact"; NYC ~15,000 listings removed, housing effect unclear | Phase 1 is realistic and low-cost; leakage/housing risk is real |

## 12. REFINED SOLUTION (after research + extra analysis)
Direction: **fewer but better listings, concentrated where the harm concentrates (historic centre)**.
- **Phase 1 – Clean up (now):** remove ghost listings; verify every CIN against the register; act on codes shared across hosts or distant flats. Precedent: Spain 2025.
- **Phase 2 – Platform rules aligned with the city (new):**
  - **120-night calendar lock** for entire homes in the historic centre unless the host uploads the city's 'premium' SCIA registration → Airbnb enforces the city's own rule at platform level, fixing symptom H3 (unverifiable >120 nights). Revenue at risk only from unregistered hosts.
  - Max 5 listings per host in the centre ("One Host, One Home" precedent in Barcelona); ranking and fee incentives away from 21+ hosts; "Venice home-sharing" badge for resident hosts.
  - Run it as a designed pilot in one sestiere first, so a clean DiD can be measured (our observational DiD failed the parallel-trend test).
- **Phase 3 – Partner with the city:** monthly data-sharing (as Airbnb agreed in Spain), part of fees to a resident-housing fund; realistic message from the research: listing cuts move rents by a few percent (Koster et al.; Garcia-López et al.), so housing needs city action too.
- **Value proposition:** better-rated, registered stock ("live like a local"); overnight guests are the tourism Venice wants (Bertocchi et al.); trust with the city prevents a Barcelona/NYC-style ban.

## 13. ADDITIONAL DATA (14 Dec): residents by area merged with Airbnb
Source: Comune di Venezia, residents by quartiere 2015 and 2025 (Anagrafe; answer to council question n.895). Script 06_listings_per_resident.py
| Area | Residents 2025 | Change 2015–25 | Airbnb listings | Listings per 1,000 residents | Active entire homes per 1,000 |
|---|---|---|---|---|---|
| Q1 San Marco–Castello–S.Elena–Cannaregio | 28,512 | −14.4% | 4,195 | **147** | 102 |
| Q2 Dorsoduro–S.Polo–S.Croce–Giudecca | 19,113 | −14.2% | 2,053 | **107** | 81 |
| Q3 Lido–Malamocco–Alberoni | 15,346 | −8.2% | 415 | 27 | 15 |
| Q4 Pellestrina–S.Pietro in Volta | 3,337 | −13.6% | 48 | 14 | 9 |
| Q5 Murano–S.Erasmo | 4,545 | −11.6% | 104 | 23 | 17 |
| Q6 Burano–Mazzorbo–Torcello | 2,310 | −17.5% | 40 | 17 | 13 |
| Mainland (quartieri 8–13) | 178,132 | −0.6% | 1,989 | 11 | 5 |
**Reading:** in the historic centre there is roughly 1 Airbnb listing for every 7 residents (Q1), 13 times the mainland rate. The centre lost ~14% of residents in 10 years; the mainland was stable.
**But:** Burano and Pellestrina also lost residents with very few listings (correlation across areas only −0.36). → Population decline is not only Airbnb (supports F6: Airbnb accelerates, not sole cause) while concentration in Q1–Q2 supports F5 and targeting the centre.
Descriptive only (7 areas): not causal.

## 7. Files
- Data: data1 (Sep 2026), data2 (Jul 2026), data3 (Mar 2026), data4 (Dec 2025)
- Scripts: 01_hidden_symptoms.py · 02_check_cin_clusters.py · 03_value_analysis.py · 04_scenarios.py (outputs in *_output.txt)
- Research notes: ../Venice_Research/
- Slides: Venice_Airbnb_Group_Presentation.pptx (to update together: add formula Y = α + βX + γZ + e to slide 7; propensity-score result to slide 8 if done)

## 8. To do before presenting
- [x] Propensity-score matching + robustness + DiD attempt (§10)
- [ ] Manual check on Airbnb of 3–4 shared-licence listings (links in 02_check_output.txt)
- [ ] Add a slide (or panel) with listings per 1,000 residents (§13)
- [ ] Update slides together; add names; split speakers; rehearse 10–15 min

## 14. CORRECTION + COMPARISON WITH THE GROUP'S DECK (14 Dec)
Group deck (Toraldo, Morka, Chen): https://toradol-colati.github.io/airbnb-venezia-presentation/ (source: github.com/toradol-colati/airbnb-venezia-presentation, slides.md)
- **Correction to §9:** the group deck cites La Nuova Venezia (8/6/2026) saying Venice's 2024 short-let regulation (basic 120 days / premium SCIA) does NOT appear to have been approved; only registration duties apply (CIR, CIN, SCIA, guest registration, tourist tax). Council minutes show the moratorium still under discussion in 2025. → Our "in force since 2025" claim (from Holidu/QuiFinanza) is doubtful. Consequences: (a) our DiD event date is unreliable (another reason to drop it); (b) our Phase 2 "calendar lock unless premium registration" relies on a rule that may not exist → drop or reword as "propose to the city".
- **Our S1 (1,543 listings, 9.6%) overstates** uncoded supply: the group counts listings that never showed a code in 4 snapshots, short stays only, centre only → 45 listings (+314 to verify). Use theirs.
- Decision: the group deck is the base; add from our work only what it lacks (see chat summary).
- **Verified 14 Dec:** VeneziaToday 26/3/2026: the Giunta's regulation "was never voted" and was postponed to the next council; Lodgify (Oct 2026): no municipal 120-day limit in force. Our §9 sources described the Oct-2024 Giunta proposal as if it were law. H3 (38% >120 nights) stays as an intensity symptom, but not as "rule-breaking".
- **S1 breakdown (1,543):** 808 shared/suspicious codes (have a code; verify, don't remove) + 735 empty. Of the 735: 383 inactive (already in S2), 324 rentals of 31+ nights (not short-lets), 7 hotel/shared → **151 active short-stay listings with no code (110 in centre), 1.9% of revenue**. Group's stricter count: 45 (+314 to verify).
