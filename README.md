# Do workers with a helpful supervisor report less exhaustion?

**Yes, in this survey.** In 2022, 35% of U.S. workers with a helpful supervisor felt used up at the end of the day often or very often. Among workers whose supervisor was not helpful, it was 63%. That is a gap of 28 percentage points (95% CI 18 to 37).

**What I recommend:** before paying for another wellness program, a nonprofit should ask its own staff two questions, one about exhaustion and one about supervisor help. The steps are in [What I would do with this](#what-i-would-do-with-this).

![Share of workers who felt used up often or very often, by how helpful their supervisor is, 2018 and 2022](charts/exhaustion_by_supervisor.png)

## Why it matters
Programs against burnout often focus on the individual worker. This pattern is a reason to also ask how supervisors support their teams. It does not prove that better supervision reduces exhaustion.

## Results

| Year | Helpful supervisor | Not helpful | Gap (95% CI) |
|---|---|---|---|
| 2018 | 32% (n = 1,209) | 51% (n = 174) | 18 points (7 to 30) |
| 2022 | 35% (n = 1,623) | 63% (n = 268) | 28 points (18 to 37) |

In both years, the share is higher at each step down in supervisor help, although the two lowest steps are too close to tell apart.

## Is it really the hours or the pay?
In 2022, no. Comparing people alike on hours, pay, occupation, age, sex and education leaves the gap almost unchanged: 29 points instead of 28.

| Year | Nothing held equal | All six held equal | Only people who answered everything, all six held equal |
|---|---|---|---|
| 2018 | 18 points (7 to 30) | 17 points (5 to 28) | 10 points (-1 to 22), n = 1,134 |
| 2022 | 28 points (18 to 37) | 29 points (19 to 39) | 28 points (17 to 40), n = 1,441 |

People with a missing answer on one of the six are kept in an "unknown" group; the last column leaves them out. The 2022 result holds either way. The 2018 result is weaker: in the last column its interval includes zero. Every step is in [data/adjusted.csv](data/adjusted.csv).

## What I would do with this
For the leadership of a nonprofit or a human services team:

1. **Ask both questions in the next staff survey**, with the same wording used here, so the answers can be set next to the national figures.
2. **Protect people's answers.** Report by team only when the group is large enough that no one can be identified.
3. **Ask what help is missing** (time, staffing, feedback, backup on hard cases) before choosing a training for supervisors.

These are reasonable first steps, not proven solutions: this survey cannot show that changing supervision lowers exhaustion.

## Next steps
1. Test it: begin supervisor support in some teams first, and compare them with the teams that begin later.
2. Find data with enough counselors and social workers. This survey has too few to report them separately.
3. Repeat the analysis when the survey asks these questions again. 2022 is the latest year that has them.

## Data
[General Social Survey](https://gss.norc.org/get-the-data/stata), NORC at the University of Chicago, 2018 and 2022. The data are real and public. They are not included here; [data/README.md](data/README.md) says where to download them.

| Column | Question | How it is used |
|---|---|---|
| `usedup` | How often during the past month have you felt used up at the end of the day? | Exhausted = often or very often |
| `suphelp` | My supervisor is helpful to me in getting the job done | Helpful = very or somewhat true |
| `hrs1`, `conrinc`, `occ10`, `age`, `sex`, `educ` | Hours, pay, occupation, age, sex, education | Held equal in `adjusted.py` |
| `wtssnrps` | Survey weight | Makes the sample represent U.S. adults |
| `vstrat`, `vpsu` | Survey design | Used for the confidence intervals |

## Cleaning (SQL)
The two files have 6,497 people. 3,274 are in the analysis. Each row that was removed has one recorded reason.

| Reason | 2018 | 2022 |
|---|---|---|
| Not asked (not working, or not given this set of questions) | 900 | 1,762 |
| No usable answer about exhaustion | 34 | 41 |
| Extra AmeriSpeak sample, not covered by the main weight | 0 | 394 |
| No usable answer about the supervisor | 31 | 61 |
| **Kept** | **1,383** | **1,891** |

**The decision that needed the most care:** the 2022 file has an extra sample of Black, Hispanic and Asian respondents with its own weight. The main analysis leaves it out so that the weights are right. Repeating the analysis with those people and their weight gives almost the same gap: 27 points (19 to 35).

## Checks
- No duplicate respondents, no rows lost, no missing values in the final table. The script stops if any of these fail.
- The percentages are calculated once in SQL and again in Python, and must match.

## What this does not show
- It is an association at one point in time. Exhausted workers may also rate their supervisors lower.
- The six factors above are the only ones held equal. Workload, health, staffing and other causes are not measured here.
- Being "used up" is one question, not a full measure of burnout.
- The 2022 survey added web interviews, so 2018 and 2022 are not strictly comparable.

## Skills in this project
- **SQL:** cleaning, one recorded reason for every row removed, automatic checks
- **Python:** confidence intervals, adjusted comparison, chart
- **Survey research:** weights, survey design, missing answers
- **Communication:** a plain answer, its limits and a recommendation

## Run it
    pip install -r requirements.txt
    python python/run.py data/GSS2018.dta data/GSS2022.dta
    python python/sensitivity.py data/GSS2022.dta
    python python/adjusted.py data/GSS2018.dta data/GSS2022.dta

| Folder | What is inside |
|---|---|
| `sql/` | Cleaning, data checks and the answer, in that order |
| `python/` | Runs the SQL, calculates the intervals and draws the chart |
| `data/` | Results and cleaning counts, with no individual answers |

## Why I looked at this
I've worked where a supervisor notices you're worn out, and I've worked where everything was about the numbers. Social services take compassion, humanity, heart and passion, and burnout is just around the corner. Supervision is key, but it has to work together with training, self-care and staff meetings.

This is my experience, not a result of the survey.

## How to cite this
Cortorreal, J. (2026). *Workers with a helpful supervisor report less exhaustion* (Version 1.0.0) [Independent data analysis]. Zenodo. https://doi.org/10.5281/zenodo.25808136

By Johany Cortorreal. I used AI (Claude) as a tool for the code, analysis and drafting. I reviewed the results and I am responsible for them.
