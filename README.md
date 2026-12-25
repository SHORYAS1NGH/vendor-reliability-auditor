# Vendor Reliability Auditor

Which online services is a small store most at risk from, and where does it need a backup?

![Dashboard](dashboard.png)

## Problem
An imaginary online clothing store depends on GitHub (code), Cloudflare (website), OpenAI (chatbot),
DigitalOcean (hosting) and Dropbox (files). It doesn't know how often they fail, how long they take
to recover or what that costs.

## How it works
Public incident feeds -> Python (hourly, while the laptop is on) -> MySQL -> Power BI (refreshed manually)

## Results (2 to 25 December 2026)
| Vendor | Incidents | Estimated loss | Action |
|---|---|---|---|
| OpenAI | 17 | Rs 1.04 lakh | Arrange a backup |
| Cloudflare | 51 | Rs 94,000 | Monitor closely |
| DigitalOcean | 2 | Rs 33,000 | Keep |
| GitHub | 9 | Rs 11,000 | Keep |
| Dropbox | 4 | Rs 7,000 | Keep |

## Assumptions and limits
- Loss of Rs 5,000 per hour is assumed
- Severity weights: critical 100%, major 50%, minor 10%. Changing them can change the ranking
- Only incidents that vendors report are counted, and many affect one feature or region
- About three weeks of data, so these are early results

## Run it
1. Run `setup.sql` in MySQL Workbench
2. `py -m pip install requests mysql-connector-python`
3. `py fetch.py` (asks for your MySQL password, or reads `MYSQL_PASSWORD`)
