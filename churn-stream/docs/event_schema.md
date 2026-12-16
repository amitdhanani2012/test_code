# Customer event schema

The contract between producers and the churn consumer. One JSON object per line.

## Fields

| Field | Type | Required | Notes |
|---|---|---|---|
| `event_id` | string | yes | Unique per event, e.g. `E000123` |
| `customer_id` | string | yes | e.g. `C00042` |
| `event_ts` | string | yes | ISO 8601, UTC, e.g. `2026-09-01T10:15:00Z` |
| `schema_version` | integer | yes | `1` or `2`; see the changelog below |
| `tenure_months` | integer | yes | Months as a customer, 1–120 |
| `monthly_spend` | number | yes | Monthly bill; unit depends on `schema_version` |
| `support_tickets` | integer | yes | Support tickets opened in the last 90 days, 0 or more |
| `plan_type` | string | yes | One of `basic`, `pro`, `enterprise` |
| `retention_calls_last_30d` | integer | yes | Calls from the retention team in the last 30 days, 0 or more |
| `region` | string | no | One of `apac`, `emea`, `na`, `latam`; informational |

Historical events in `data/history.jsonl` also carry `churn_label`: `"churned"` or `"retained"`.

## Rules

- Numbers should be sent as JSON numbers. Some producers send numeric strings such as `"12"` instead; how to handle them is the consumer's call.
- `null` is not a valid value for a required field.
- Extra fields are allowed and ignored.
- `event_id` should be unique, but producers retry, so the same event can arrive more than once.

## Changelog

| `schema_version` | Change |
|---|---|
| 1 | First version. `monthly_spend` is in US dollars, e.g. `45.37`. |
| 2 | Billing service migration: `monthly_spend` is in US cents, as an integer, e.g. `4537`. All other fields unchanged. |
