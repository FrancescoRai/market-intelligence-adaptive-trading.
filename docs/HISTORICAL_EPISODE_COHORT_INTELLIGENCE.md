# Historical Episode Cohort Intelligence (0.2)

Aggregation now produces overall, single-dimension slices for every recorded context field, and joint-context cohorts when multiple categorical labels are available. Cohorts must meet a configurable minimum sample size for metric disclosure. Duplicate episode IDs in either input are rejected. Only matching reviewed episodes with mature horizon metrics contribute.

Descriptive summaries include mean/median return, positive-path fraction and excursions. No inference, calibration, strategy profitability, execution or trade simulation is produced. Tests written; not executed.
