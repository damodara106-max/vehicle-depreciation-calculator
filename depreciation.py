"""
Vehicle depreciation calculator (cars and motorcycles, India).

Rule-based estimate: a segment-specific age curve (steeper first year, then a
steady yearly rate) multiplied by adjustments for mileage, owners, fuel,
transmission, condition, accidents, service records and registration state.

The rates are assumptions, not values learned from sales data. To improve
accuracy, replace fair_value() with a model trained on real listings.

Run:  python depreciation.py
Or:   python depreciation.py --type car --segment 0 --price 1000000 \
          --year 2023 --month 1 --km 36000 --owners 1 --fuel petrol \
          --transmission manual --condition good --accident none \
          --service part --registration same --listed 700000
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date

# (label, first-year drop, yearly rate after year one)
SEGMENTS = {
    "car": [
        ("Budget hatchback (Alto, S-Presso, Kwid)", 0.12, 0.085),
        ("Midsize hatchback (Swift, WagonR, Grand i10 Nios)", 0.1, 0.075),
        ("Premium hatchback (Baleno, i20, Altroz)", 0.11, 0.08),
        ("Compact sedan (Dzire, Aura, Amaze)", 0.12, 0.085),
        ("Midsize sedan (Verna, City, Slavia)", 0.13, 0.09),
        ("Sub-compact SUV (Punch, Exter, Magnite, Kiger)", 0.1, 0.075),
        ("Compact SUV (Venue, Brezza, Nexon, Sonet)", 0.1, 0.07),
        ("Midsize SUV (Creta, Seltos, Grand Vitara, Kushaq)", 0.11, 0.075),
        ("Large or executive SUV (XUV700, Hector, Harrier, Safari)", 0.11, 0.08),
        ("MPV (Ertiga, Innova, XL6, Carens)", 0.1, 0.07),
        ("Luxury (BMW, Mercedes, Audi, Volvo)", 0.17, 0.12),
        ("Electric car", 0.17, 0.12),
    ],
    "bike": [
        ("Commuter 100-125cc (Splendor, Shine, Passion)", 0.14, 0.11),
        ("Scooter (Activa, Jupiter, Access)", 0.11, 0.1),
        ("Sport commuter 150-200cc (Pulsar, FZ, Apache, R15)", 0.14, 0.1),
        ("Mid-size 350cc (Honda, Jawa, Benelli)", 0.14, 0.1),
        ("Royal Enfield (Classic, Hunter, Bullet, Meteor)", 0.1, 0.09),
        ("Premium 250-500cc (KTM, Triumph, Himalayan)", 0.15, 0.11),
        ("Superbike or litre-class", 0.18, 0.12),
        ("Electric two-wheeler", 0.22, 0.16),
    ],
}
OWNER_ADJ = [0.0, -0.06, -0.12, -0.18]  # 1st, 2nd, 3rd, 4th or more
CONDITION_ADJ = {"exc": 0.04, "good": 0.0, "fair": -0.07, "poor": -0.15}
ACCIDENT_ADJ = {"none": 0.0, "minor": -0.04, "major": -0.15}
SERVICE_ADJ = {"full": 0.02, "part": 0.0, "none": -0.03}


@dataclass
class Vehicle:
    vtype: str = "car"            # "car" or "bike"
    segment: int = 0              # index into SEGMENTS[vtype]
    price: float = 1_000_000      # original ex-showroom price (INR)
    year: int = date.today().year - 3
    month: int = 1                # 1-12
    km: float = 36_000
    owners: int = 1               # 1 to 4 (4 = four or more)
    fuel: str = "petrol"          # petrol, diesel, cng, ev
    transmission: str = "manual"  # manual, auto (cars only)
    condition: str = "good"       # exc, good, fair, poor
    accident: str = "none"        # none, minor, major
    service: str = "part"         # full, part, none
    registration: str = "same"    # same, other
    listed: float | None = None   # listing price to check (optional)


def vehicle_age(v: Vehicle, today: date | None = None) -> float:
    today = today or date.today()
    return max(0.0, (today.year - v.year) + (today.month - v.month) / 12)


def base_curve(price: float, age: float, d1: float, r: float) -> float:
    if age <= 0:
        return price
    if age < 1:
        return price * (1 - d1 * age)
    return price * (1 - d1) * (1 - r) ** (age - 1)


def adjustments(v: Vehicle, age: float, km: float) -> list[tuple[str, float]]:
    per_year = 12_000 if v.vtype == "car" else 8_000
    rate = 0.005 if v.vtype == "car" else 0.006
    excess = km - per_year * max(age, 0.25)
    km_adj = max(-0.22, min(0.08, -(excess / 1000) * rate))

    fuel_adj = 0.0
    if v.fuel == "diesel" and age > 8:
        fuel_adj = -0.06
    elif v.fuel == "cng":
        fuel_adj = -0.02
    elif v.fuel == "petrol" and age > 12:
        fuel_adj = -0.03

    out = [
        (f"Mileage vs typical use ({per_year // 1000}k km a year)", km_adj),
        ("Ownership history", OWNER_ADJ[min(max(v.owners, 1), 4) - 1]),
        ("Fuel type and age rules", fuel_adj),
    ]
    if v.vtype == "car":
        out.append(("Transmission", 0.02 if v.transmission == "auto" else 0.0))
    out += [
        ("Condition", CONDITION_ADJ[v.condition]),
        ("Accident history", ACCIDENT_ADJ[v.accident]),
        ("Service records", SERVICE_ADJ[v.service]),
        ("Registration state", -0.04 if v.registration == "other" else 0.0),
    ]
    return out


def fair_value(v: Vehicle, age: float, km: float) -> float:
    _, d1, r = SEGMENTS[v.vtype][v.segment]
    value = base_curve(v.price, age, d1, r)
    for _, adj in adjustments(v, age, km):
        value *= 1 + adj
    return max(value, v.price * 0.03)


def verdict(listed: float, fair: float) -> tuple[str, str]:
    d = (listed - fair) / fair
    if d > 0.12:
        return "Overpriced", f"about {d:.0%} above fair value"
    if d > 0.05:
        return "Slightly high", f"about {d:.0%} above fair value"
    if d >= -0.05:
        return "Fairly priced", "within about 5% of fair value"
    if d >= -0.15:
        return "Below market", f"about {-d:.0%} under fair value"
    return "Unusually cheap", f"{-d:.0%} under fair value; check history and papers"


def calculate(v: Vehicle) -> dict:
    age = vehicle_age(v)
    label, d1, r = SEGMENTS[v.vtype][v.segment]
    per_year = v.km / age if age > 0.25 else (12_000 if v.vtype == "car" else 8_000)

    fair = fair_value(v, age, v.km)
    pad = 0.05 + 0.005 * age
    result = {
        "age_years": age,
        "segment": label,
        "fair_value": fair,
        "range": (fair * (1 - pad), fair * (1 + pad)),
        "value_lost": v.price - fair,
        "total_depreciation": (v.price - fair) / v.price,
        "avg_yearly_rate": 1 - (fair / v.price) ** (1 / age) if age > 0.1 else None,
    }

    running = base_curve(v.price, age, d1, r)
    steps = [("Base value from age", running - v.price, running)]
    for name, adj in adjustments(v, age, v.km):
        delta = running * adj
        running += delta
        steps.append((name, delta, running))
    result["breakdown"] = steps

    forecast, prev = [], fair
    for i in range(1, 4):
        a = age + i
        val = fair_value(v, a, per_year * a)
        forecast.append((a, val, fair - val, 1 - val / prev))
        prev = val
    result["forecast"] = forecast

    if v.listed:
        result["listing"] = (v.listed, *verdict(v.listed, fair))
    return result


def inr(x: float) -> str:
    """Format in Indian digit grouping, e.g. 12,34,567."""
    n = int(round(abs(x)))
    s = str(n)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return ("-" if x < 0 else "") + "₹" + s


def report(v: Vehicle) -> str:
    r = calculate(v)
    lo, hi = r["range"]
    lines = [
        f"Segment: {r['segment']}",
        f"Vehicle age: {r['age_years']:.1f} years",
        f"Estimated fair value: {inr(r['fair_value'])}  (range {inr(lo)} to {inr(hi)})",
        f"Total depreciation: {r['total_depreciation']:.1%}  ({inr(r['value_lost'])} lost)",
    ]
    if r["avg_yearly_rate"] is not None:
        lines.append(f"Average yearly rate: {r['avg_yearly_rate']:.1%}")
    if "listing" in r:
        listed, title, why = r["listing"]
        lines.append(f"Listing check: {inr(listed)} is {title.lower()} ({why})")
    lines.append("\nWhat moved the price")
    for name, delta, after in r["breakdown"]:
        sign = "+" if delta >= 0 else "-"
        lines.append(f"  {name:<44}{sign}{inr(abs(delta)):>12}  ->  {inr(after):>12}")
    lines.append("\nNext three years")
    for a, val, lost, drop in r["forecast"]:
        lines.append(f"  age {a:>4.1f}: {inr(val):>12}   lost {inr(lost):>11}   yearly drop {drop:.1%}")
    lines.append("\nRule-based estimate; rates are assumptions, not a quote.")
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description="Vehicle depreciation calculator")
    p.add_argument("--type", dest="vtype", choices=["car", "bike"], default="car")
    p.add_argument("--segment", type=int, default=0, help="index of the segment (see SEGMENTS)")
    p.add_argument("--price", type=float, default=1_000_000)
    p.add_argument("--year", type=int, default=date.today().year - 3)
    p.add_argument("--month", type=int, default=1)
    p.add_argument("--km", type=float, default=36_000)
    p.add_argument("--owners", type=int, default=1)
    p.add_argument("--fuel", choices=["petrol", "diesel", "cng", "ev"], default="petrol")
    p.add_argument("--transmission", choices=["manual", "auto"], default="manual")
    p.add_argument("--condition", choices=list(CONDITION_ADJ), default="good")
    p.add_argument("--accident", choices=list(ACCIDENT_ADJ), default="none")
    p.add_argument("--service", choices=list(SERVICE_ADJ), default="part")
    p.add_argument("--registration", choices=["same", "other"], default="same")
    p.add_argument("--listed", type=float, default=None)
    a = p.parse_args()
    print(report(Vehicle(**vars(a))))


if __name__ == "__main__":
    main()