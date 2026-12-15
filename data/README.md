# Sample data (fictional person)

All data describes **Gutsy Gautam Fibrewala, a fictional person** created for a course project. Names, medications, lab values and gut scores are invented.

| File | What it holds |
|---|---|
| settings.csv | Plan start date and phase lengths (Phase 1: 2 weeks, Phase 2: 8, Phase 3: 2) |
| profile.csv | Profile facts and body metrics |
| food_rules.csv | ~275 foods. `Report P1..P3` = gut report chart; `FINAL P1..P3` = codes the planner must obey (after blood-work overrides) |
| freq_codes.csv | Code meanings and weekly caps: NEVER 0, WEEKLY 1, E3D 2, EOD 4, DAILY 7, FREE no cap |
| rules.csv | 29 dos and don'ts with type, phases and priority |
| meds_supplements.csv | Medications/supplements, timing, spacing from levothyroxine |
| daily_routine.csv | Day timeline relative to wake time |
| report_meals.csv | 63 dishes from the gut report meal plans, by phase and slot |
| dish_ingredients.csv | One row per ingredient per dish (join to food_rules on Food) |
| report_guidelines.csv | Per-phase add / restrict / avoid guidance and daily drinks |
| synonyms.csv | Everyday food words mapped to food_rules names |
| daily_targets.csv | Daily/weekly habit targets |
| blood_results.csv | 55 blood/urine results + tests not yet done, with ranges and targets |
| lab_log.csv | All lab values over time (long format) incl. weekly weight and BP |
| retest_plan.csv | What to retest and when |
| gut_scores.csv | 56 gut microbiome scores with healthy ranges |
| gut_microbes.csv | 93 microbes, pathogens and probiotic strains |
| daily_log.csv | 28 days of daily check-offs (16 Nov - 13 Dec 2026) |
