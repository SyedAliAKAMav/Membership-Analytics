"""Deterministic synthetic subscription and shopping data; no real customer information."""
import csv
import random
from pathlib import Path
from datetime import date, timedelta

ROOT = Path(__file__).resolve().parents[1]
START = date(2025, 1, 1)
MONTHS = 12
END = date(2026, 1, 1)
SEED = 42


def date_for_month(m):
    return date(2025 + m // 12, m % 12 + 1, 1)


def write(name, fields, rows):
    with (ROOT / "seeds" / (name + ".csv")).open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(fields)
        writer.writerows(rows)


def main():
    rng = random.Random(SEED)
    (ROOT / "seeds").mkdir(exist_ok=True)
    calendar = [(m, date_for_month(m).isoformat()) for m in range(MONTHS)]
    products = [
        (1, "Daily Cleanser", "Skincare", 0, 15, 6),
        (2, "Hydration Serum", "Skincare", 0, 24, 9),
        (3, "Everyday Lip Balm", "Makeup", 0, 10, 3),
        (4, "Barrier Cream", "Skincare", 2, 28, 12),
        (5, "Soft Focus Blush", "Makeup", 4, 19, 7),
        (6, "Night Repair Oil", "Skincare", 6, 32, 14),
        (7, "Body Polish", "Bodycare", 8, 21, 9),
        (8, "Winter Hand Cream", "Bodycare", 11, 14, 5),
    ]
    product_rows = [(pid, name, cat, month, (date_for_month(month)-START).days, price, cost)
                    for pid, name, cat, month, price, cost in products]
    members, orders = [], []
    n = 0
    for join in range(MONTHS):
        for _ in range(85 + 4 * join):
            n += 1
            channel = rng.choices(["Organic", "Paid Social", "Referral"], [35, 40, 25])[0]
            cac, base_hazard = {"Organic": (9, .055), "Paid Social": (32, .105),
                                "Referral": (15, .045)}[channel]
            engagement = rng.uniform(.25, .85)
            cancel = MONTHS
            # Cancel month is the first inactive month; no reactivations are simulated.
            for m in range(join + 1, MONTHS):
                hazard = base_hazard + (.055 if engagement < .45 else 0) + (.025 if m == join + 1 else 0)
                if rng.random() < hazard:
                    cancel = m
                    break
            members.append((n, join, cancel, channel, cac, 10))
            for m in range(join, cancel):
                if rng.random() >= engagement:
                    continue
                for _ in range(1 + int(rng.random() < .2)):
                    day = date_for_month(m) + timedelta(days=rng.randrange((date_for_month(m+1)-date_for_month(m)).days))
                    available = [p for p in products if p[3] <= m]
                    product = rng.choices(available, [2 if p[3] == m and m else 1 for p in available])[0]
                    pid, _, _, _, price, cost = product
                    units = rng.choices([1, 2, 3], [80, 17, 3])[0]
                    discount = 0.1 if rng.random() < .14 else 0
                    orders.append((len(orders)+1, n, pid, m, (day-START).days, units,
                                   round(price * units * (1-discount), 2), cost * units))
    write("raw_months", ["month_index", "month_start"], calendar)
    write("raw_members", ["member_id", "join_month", "inactive_month", "channel", "acquisition_cost", "monthly_fee"], members)
    write("raw_products", ["product_id", "product_name", "category", "launch_month", "launch_day", "unit_price", "unit_cost"], product_rows)
    write("raw_orders", ["order_id", "member_id", "product_id", "order_month", "order_day", "units", "net_revenue", "product_cost"], orders)
    write("raw_config", ["observation_months", "cutoff_day"], [(MONTHS, (END-START).days)])
    print(f"Generated {len(members):,} synthetic members, {len(orders):,} orders and {len(products)} products.")


if __name__ == "__main__":
    main()
