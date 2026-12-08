# Weights survey (Stage 3.2, launched in week 4)

The survey asks car buyers to rank the four score categories by importance. The answers set the default weights for scoring v2 in Stage 3. It needs replies from at least 30 car buyers. Open it this week and close it on **Sun 3 Jan 2027**, the day before Stage 3 starts.

## Questions (paste into Google Forms)

**Title:** Which matters most when you choose a car?

**Description:** 5 quick questions (the last one optional), about 1 minute. Anonymous: no name or email collected. The answers set how RevRank, a student car-ranking project, weighs each part of a car's score.

1. **Do you own a car, or plan to buy one in the next 2 years?** (Multiple choice, required)
   - Own a car
   - Plan to buy one
   - Both
   - Neither
2. **What's your budget for your next car (ex-showroom)?** (Multiple choice, required)
   - Under ₹6 lakh
   - ₹6–10 lakh
   - ₹10–15 lakh
   - ₹15–25 lakh
   - Over ₹25 lakh
3. **Which kind of car are you most interested in?** (Multiple choice, required)
   - Hatchback
   - Sedan
   - Compact SUV (under 4 m, e.g. Nexon, Brezza)
   - SUV (e.g. Creta, XUV700)
   - MUV (e.g. Ertiga, Innova)
   - EV (any electric car)
4. **Rank these by how much they matter when you choose a car** (Multiple choice grid, required)
   - Rows:
     - Power
     - Efficiency
     - Value
     - Safety
   - Columns:
     - 1 (most important)
     - 2
     - 3
     - 4 (least important)
   - Keep the row names exactly as above (the script matches them). Put each row's meaning in the question description:
     - Power: pick-up and power for the car's weight
     - Efficiency: kmpl, or km per kWh for an EV
     - Value: performance for the price
     - Safety: crash test (NCAP) rating
5. **Anything else that matters to you when choosing a car?** (Short answer, optional)

## Form settings

- Settings → Responses: **Collect email addresses: Do not collect**. Turn sign-in limits off, so people without a Google account can answer.
- Question 4: under ⋮, turn on **Limit to one response per column**, so each rank is used once. Also turn on **Shuffle row order**, so Power isn't always read first.
- Only questions 1–4 are needed for the weights. Question 5 is there to spot a category the plan is missing.

## Sharing

Send the link to people who actually buy cars: family, friends who've bought recently, and car groups or forums you're part of. Don't post it anywhere that pays for responses. Check the response count each week; at 30 or more, the weights are usable.

## Turning replies into weights

In Google Forms, open Responses → ⋮ → Download responses (.csv), then run from `backend/`:

```bash
python -m scoring.survey path/to/responses.csv
```

How it works: rank 1 earns 4 points, rank 2 earns 3, rank 3 earns 2 and rank 4 earns 1. A category's weight is its average points divided by the total, so the four weights add up to 1. People who answered "Neither" to question 1 are left out, and so are rankings that use a rank twice. The script also prints the weights by question 3's answer, for reference.
