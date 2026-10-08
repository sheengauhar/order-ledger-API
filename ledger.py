import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


DATA_DIR = Path(__file__).parent / "data"
IST = ZoneInfo("Asia/Kolkata")


def load_orders():
    orders = []

    with open(DATA_DIR / "orders.jsonl", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                orders.append(json.loads(line))

    return orders


def load_rates():
    with open(DATA_DIR / "rates.json", encoding="utf-8") as file:
        return json.load(file)["usd_per_unit"]


def parse_datetime(value):
    """
    Convert an ISO timestamp into a timezone-aware datetime
    in Asia/Kolkata.
    """
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt.astimezone(IST)


def get_current_orders(orders):
    """
    If an order ID appears more than once,
    keep the row with the latest updated_at.
    """

    current = {}

    for order in orders:
        order_id = order["id"]

        if (
            order_id not in current
            or parse_datetime(order["updated_at"])
            > parse_datetime(current[order_id]["updated_at"])
        ):
            current[order_id] = order

    return list(current.values())


def to_usd(order, rates):
    return order["amount"] * rates[order["currency"]]


def filter_orders(
    orders,
    region=None,
    product=None,
    customer=None,
    start_date=None,
    end_date=None,
):
    """
    Filter current orders by the dimensions supplied.
    Dates are interpreted in Asia/Kolkata.
    """

    result = []

    for order in orders:

        if region and order["region"].lower() != region.lower():
            continue

        if product and order["product"].lower() != product.lower():
            continue

        if customer and order["customer"].lower() != customer.lower():
            continue

        created = parse_datetime(order["created_at"])

        if start_date and created < start_date:
            continue

        if end_date and created >= end_date:
            continue

        result.append(order)

    return result


def calculate_revenue(orders, rates):
    """Calculate USD revenue from paid orders."""
    return sum(
        to_usd(order, rates)
        for order in orders
        if order["status"] == "paid"
    )


def calculate_refunds(orders, rates):
    """Calculate USD value of refunded orders."""
    return sum(
        to_usd(order, rates)
        for order in orders
        if order["status"] == "refunded"
    )


def group_revenue_by(orders, rates, field):
    """Return USD revenue grouped by a field such as region or product."""
    totals = {}

    for order in orders:
        if order["status"] != "paid":
            continue

        key = order[field]
        totals[key] = totals.get(key, 0) + to_usd(order, rates)

    return {
        key: round(value, 2)
        for key, value in totals.items()
    }


def group_refunds_by(orders, rates, field):
    """Return USD refunds grouped by a field."""
    totals = {}

    for order in orders:
        if order["status"] != "refunded":
            continue

        key = order[field]
        totals[key] = totals.get(key, 0) + to_usd(order, rates)

    return {
        key: round(value, 2)
        for key, value in totals.items()
    }


def count_orders_by(orders, field, status=None):
    """Count current orders grouped by a field."""
    totals = {}

    for order in orders:
        if status and order["status"] != status:
            continue

        key = order[field]
        totals[key] = totals.get(key, 0) + 1

    return totals


def answer_query(
    orders,
    rates,
    metric="revenue",
    region=None,
    product=None,
    customer=None,
    start_date=None,
    end_date=None,
):
    filtered = filter_orders(
        orders,
        region=region,
        product=product,
        customer=customer,
        start_date=start_date,
        end_date=end_date,
    )

    if metric == "revenue":
        answer = calculate_revenue(filtered, rates)

    elif metric == "refunds":
        answer = calculate_refunds(filtered, rates)

    else:
        raise ValueError(f"Unknown metric: {metric}")

    return round(answer, 2)




if __name__ == "__main__":
    orders = load_orders()
    rates = load_rates()

    current_orders = get_current_orders(orders)

    print("Total rows:", len(orders))
    print("Current orders:", len(current_orders))

    paid_orders = [
        order
        for order in current_orders
        if order["status"] == "paid"
    ]

    revenue = sum(
        to_usd(order, rates)
        for order in paid_orders
    )

    print("Paid orders:", len(paid_orders))
    print("Total revenue USD:", round(revenue, 2))


#TEST
