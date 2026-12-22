FINDINGS = [
 ("Punctuality deteriorated",
  "On-time arrival fell from 89.2% in 2015 to 81.9% in 2018 (January to November), while average arrival delay rose from 4.1 to 6.6 minutes.",
  "Review recovery plans and set route-level targets."),
 ("June and July are weak points",
  "Across all years, June (82.0%) and July (81.1%) were the least punctual months, against 89.3% in March.",
  "Plan extra maintenance, staff and spare trains before June."),
 ("The mix of delay causes shifted",
  "Traffic management and rolling stock together rose from 30.0% of attributed late arrivals in 2015 to 41.1% in 2018.",
  "Investigate timetabling, congestion and fleet reliability, which management can influence."),
]
LIMITS = """- Records are monthly totals per route, so single incidents and days cannot be examined.
- 2018 stops at November and its service type was blank; it was recovered from earlier years, with unmatched routes marked Unknown.
- The file does not define how late a train must be to count as late.
- Seven route-months with average delay below -30 minutes are excluded from the delay average only.
- Cause figures are estimates: recorded share multiplied by late trains. Rows without causes are omitted.
- Cancellation spikes in June 2016 and April to June 2018 coincide with SNCF strikes, which the data does not record.
- Results show association, not cause."""
