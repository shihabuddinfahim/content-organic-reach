# Posting test: 4 weeks

Goal: find the best posting time, format and daily volume for the personal page, using real data.

## Current operating rules
- Output: 1-2 posts per day, raw footage, basic caption.
- Platforms: Instagram first, Facebook as the same post, caption adjusted.
- Every post logged in `tracking.csv` within 24 hours of posting.

## Week-by-week test

| Week | Variable tested | Setup |
|---|---|---|
| 1 | Baseline | All posts at 20:30 BDT. Log everything. |
| 2 | Time | Alternate 12:30 and 20:30 BDT, same format. |
| 3 | Time | Alternate 20:30 and 22:30 BDT, same format. |
| 4 | Confirm | Best 2 slots from weeks 2-3. Compare. |

Change only one variable at a time (time, format or hook).

## Metrics (in this order)
1. Reach at 48 hours
2. Saves
3. Profile visits and follows
4. DM keyword leads
5. Likes and comments (lowest weight)

Compare posts within the same format only (Reel vs Reel, raw footage vs raw footage).

## Decision rules
- Minimum 6 posts per slot before deciding. Fewer than 6 means "no decision yet".
- A slot is "best" when it beats the median of the other slots by 20% or more on reach at 48 hours, in two separate weeks.
- Differences smaller than 20%, or swinging up and down, mean no change.
- Ignore single viral posts when deciding. Use the median.

## Checkpoints
- Day 14: first read. Check data quality, not winners.
- Day 28: decide the primary slot and daily volume.
- Day 60: re-test if reach has dropped by 30% or more.

## Data pull (after posting)
1. Export from Meta (Instagram Insights and Facebook Page Insights) into `tracking.csv` weekly.
2. Cross-check with Windsor.ai: `facebook-organic` and `instagram` skills. Compare against the CSV.
3. If the two sources differ by more than 10%, record both and note the reason.

## Weekly review
Use `analytics/weekly-review.md`. Keep one decision per week only.
