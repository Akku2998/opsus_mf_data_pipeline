## 1. What I found in the data

The two feeds contain different coverage: day 1 has records that are absent on
day 2, and the metadata contains schemes absent from both feeds. Day 1 also has
a duplicate scheme code (100193) with two different NAV values. Two malformed
rows do not have six semicolon-separated fields. I treated the scheme code as
the identity, as required, and checked duplicate and missing-day coverage
explicitly rather than letting an inner join hide it.

## 2. Decisions made

Metadata is authoritative for AMC, SEBI category, plan, and option when a code
is present; feed values are retained as a fallback for unmatched feed codes.
Malformed rows are rejected. For a duplicate scheme/date, the final feed value
is stored but the row is marked duplicate and excluded from the report. A
scheme must have positive NAVs on both dates and a change no larger than 50% to
contribute to an AMC median. Medians are rounded to four decimal places.

## 3. What I did not do

I did not build a feed download or scheduler, historical partitioning, schema
migrations beyond the small duplicate-column compatibility change, or alert
delivery. With another day I would add a raw immutable landing table, richer
data-quality metrics, and a production scheduler with retry and backfill
behavior.

## 4. What breaks first in production

The parser is most exposed to an upstream format change. A changed header,
delimiter, or category layout could reduce the parsed row count or silently
drop records. The scheduled job should fail on a low parsed-row threshold and
publish counts for input rows, parsed rows, malformed rows, duplicate codes,
missing dates, and exclusions. Those metrics should page the pipeline owner;
the generated report should not be published when the quality gate fails.

## 5. AI workflow

I used GitHub Copilot to inspect the repository, identify missing boundaries,
draft the metadata loader, extract report metrics and validation, and write
focused tests and documentation. I reviewed the data and overrode the initial
simple upsert approach: the feed contains a duplicate code, so I added an
explicit duplicate quality flag instead of silently accepting whichever value
was processed last. I also corrected an inferred hard-coded-date approach to
derive dates from the loaded data.

## 6. Time taken

Approximately 4 hours, including data inspection, implementation, tests, and
local validation.
