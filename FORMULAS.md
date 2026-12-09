# Formulas used

Symbols: P = original ex-showroom price, t = vehicle age in years,
d1 = first-year drop, r = yearly rate after year one (both set by segment).

## 1. Age
t = (current year − purchase year) + (current month − purchase month) / 12

## 2. Base value from age
- t < 1:  Base = P × (1 − d1 × t)
- t ≥ 1:  Base = P × (1 − d1) × (1 − r)^(t − 1)

Example: P = ₹10,00,000, d1 = 13%, r = 9%, t = 3.92
Base = 10,00,000 × 0.87 × 0.91^2.92 ≈ ₹6,60,780

## 3. Adjustments (each multiplies the running value by 1 + adj)
| Factor | Rule |
|---|---|
| Mileage | expected = 12,000 km/yr (car) or 8,000 (bike) × max(t, 0.25); adj = clamp(−(km − expected)/1000 × k, −22%, +8%), k = 0.5% car, 0.6% bike |
| Owners | 1st 0%, 2nd −6%, 3rd −12%, 4th+ −18% |
| Fuel | diesel older than 8 yrs −6%; CNG −2%; petrol older than 12 yrs −3% |
| Transmission (cars) | automatic +2% |
| Condition | excellent +4%, good 0%, fair −7%, poor −15% |
| Accident | none 0%, minor −4%, major −15% |
| Service records | full +2%, partial 0%, none −3% |
| Registration | another state −4% |

## 4. Fair value
Fair = Base × Π (1 + adj_i), never below 3% of P

Example (above): mileage excess = 36,000 − 12,000 × 3.92 = −11,040 km,
adj = +5.5%, so Fair ≈ 6,60,780 × 1.055 ≈ ₹6,97,123

## 5. Outputs
- Range = Fair × (1 ± (5% + 0.5% × t))
- Total depreciation = (P − Fair) / P
- Average yearly rate = 1 − (Fair / P)^(1 / t)
- Forecast for year i: Fair(t + i, km = (km / t) × (t + i))

## 6. Listing verdict
d = (listed − Fair) / Fair
- d > 12%: overpriced · 5% to 12%: slightly high · −5% to 5%: fairly priced
- −15% to −5%: below market · under −15%: unusually cheap, verify the car

All rates are assumptions, not values learned from sales data.
