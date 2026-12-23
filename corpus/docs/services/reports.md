# reports: service reference

The reports service builds scheduled reports and large exports for customers. It is owned by the Insights team.

## Error codes

### RPT-8801 export too large

The export would be above 20 million rows. Split it by month.

### RPT-8805 link expired

The download link is older than 7 days. Create a new link. The file is still there for 30 days.

### RPT-8811 schedule paused

The report failed 5 times in a row and was paused. Fix the filter and switch it on again.

### RPT-8816 column removed

The report uses a column that no longer exists. The release notes name the replacement.

### RPT-4102 warehouse refused

The query was stopped by the cost guard. Add a date filter.

### RPT-4120 warehouse slow

The query ran for more than 30 minutes. It is moved to the night queue.

## Configuration

| Key | Default | Meaning |
| --- | --- | --- |
| `reports.max_parallel` | 6 | Exports that can run at the same time |
| `reports.link_days` | 7 | Lifetime of a download link |
| `reports.file_days` | 30 | How long the export file is kept |
| `reports.max_rows` | 20000000 | Largest export in rows |
| `reports.pause_after_failures` | 5 | Failures in a row before a schedule is paused |
