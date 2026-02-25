# Data Schema

Use UTF-8 CSV with header row.

## Required Columns

- `ticker`: stock code, e.g. `600519.SH`, `000858.SZ`.
- `name`: stock name.
- `fundamental`: normalized score in [0, 1].
- `technical`: normalized score in [0, 1].
- `flow`: normalized score in [0, 1].
- `event`: normalized score in [0, 1].

## Optional Columns

- `risk_flag`: normalized risk pressure in [0, 1]. Higher means higher penalty.
- Any extra columns are preserved in output.

## Example

```csv
ticker,name,fundamental,technical,flow,event,risk_flag,sector
600519.SH,贵州茅台,0.78,0.66,0.54,0.60,0.10,食品饮料
000858.SZ,五粮液,0.73,0.71,0.58,0.52,0.15,食品饮料
300750.SZ,宁德时代,0.69,0.63,0.60,0.66,0.20,电池
```
