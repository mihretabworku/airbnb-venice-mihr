# Airbnb in Venice: Mihr's part of the group project

EM1418 Data Driven Competitive Strategy and Technology Analysis, Ca' Foscari (Prof. Rullani).

**CEO question:** *Reduce the number of short-let listings in Venice to be better perceived by the Municipality and inhabitants, without diminishing Airbnb's value proposition. How?*

This repo is my work. It's meant to be **merged with the main deck** ([airbnb-venezia-presentation](https://github.com/toradol-colati/airbnb-venezia-presentation)), not to replace it.

## Where to start
1. **`00_PROJECT_MASTER.md`**: the whole process in one document (symptoms → formulations → analysis → solution). Section 14 has the corrections after comparing with the main deck.
2. `process/`: the symptom list, hidden symptoms, formulation notes and the research sources used.
3. `analysis/`: Python scripts (`.py`) and their results (`_output.txt`).

## The process I followed (Baer, Dirks & Nickerson 2012)
| Step | What | Where |
|---|---|---|
| 1. Framing | List of symptoms, then a web of symptoms A–E, with out-of-perimeter items set aside | Master §2, `process/00_…`, `process/Paper…` |
| 2. Hidden symptoms | Symptoms nobody complains about but the data shows (H1–H9) | Master §2, `analysis/01_…`, `analysis/02_…` |
| 3. Formulating | 6 alternative causes F1–F6 → chosen **F2+F3: "the problem is WHICH listings, not how many"** | Master §3 |
| 4. Feedback | From research papers (no interviews) | Master §4 |
| 5. Analysis | Value test, scenarios, robustness | `analysis/03_…` to `06_…` |
| 6. Solution | Phased plan | Master §6, §12 |

## What this adds to the main deck
1. **The method made visible**: web of symptoms + formulations table with the choice and the reasons.
2. **Proof that value is kept** (`03_value_analysis.py`, `05_robustness_psm_did.py`): "problem listings" (hosts with 21+ listings, whole buildings run by one host, suspicious licence codes) vs similar normal listings → **lower ratings and fewer bookings, no evidence of more revenue**. Course tools used:
   - regression with controls, Y = α + βX + γZ + e, with neighbourhood fixed effects and robust SE
   - nearest-neighbour matching
   - propensity score
   - 6 robustness specifications
3. **Hidden symptoms**:
   - ~800 listings sharing licence codes (to verify manually; links in `analysis/02_check_output.txt`)
   - ~100 whole buildings run as tourist flats
   - seasonal on/off switching
   - ~18% ghost listings (no review in 12 months)
4. **Ghost clean-up** as a quick first step (~18% of listings, ~0% of revenue).

## Known errors (already corrected; see Master §14)
- **The 120-day regime is NOT in force.** The Giunta's regulation was never voted by the council. So the DiD in `05_…` has no real event and is **not valid**, and the "calendar lock tied to premium registration" idea is dropped.
- **Scenario S1 (1,543 unlicensed listings) overstates the number.** Real active short-stay listings with no code ≈ 151. Use the main deck's stricter count (45 + 314 to verify).
- `slides/first_draft_deck_OUTDATED.pptx` was made before these corrections. Use it for ideas only.

## Data (not included, too large)
- Inside Airbnb Venice snapshots, downloaded from insideairbnb.com. Put them next to the scripts:
  - `data1/` = Sep 2026
  - `data2/` = Jul 2026
  - `data3/` = Mar 2026
  - `data4/` = Dec 2025
- Residents by area: Comune di Venezia (numbers typed into `06_listings_per_resident.py`, source in the file).
