import re
from datetime import datetime
from ledger import (
    IST,
    filter_orders,
    calculate_revenue,
    calculate_refunds,
    group_revenue_by,
    group_refunds_by,
    count_orders_by,
)

REGIONS = [
    "North",
    "South",
    "East",
    "West",
    "Central",
]


def find_region(question):
    question_lower = question.lower()

    for region in REGIONS:
        if region.lower() in question_lower:
            return region

    return None

PRODUCTS = [
    "Rice Cooker",
    "Air Fryer",
    "Kettle",
    "Mixer",
    "Juicer",
    "Blender",
    "Grinder",
    "Toaster",
]

def find_product(question):
    question_lower = question.lower()

    for product in PRODUCTS:
        product_lower = product.lower()

        if product_lower in question_lower:
            return product

        if product_lower.replace(" ", "") in question_lower.replace(" ", ""):
            return product

        if product_lower + "s" in question_lower:
            return product

    return None

MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

def find_month(question):
    question_lower = question.lower()

    for month_name, month_number in MONTHS.items():
        if month_name in question_lower:
            year_match = re.search(
                rf"\b{month_name}\s+(20\d{{2}})\b",
                question_lower,
            )

            if year_match:
                year = int(year_match.group(1))
                return year, month_number

    return None

def month_range(year, month):
    start = datetime(year, month, 1, tzinfo=IST)

    if month == 12:
        end = datetime(year + 1, 1, 1, tzinfo=IST)
    else:
        end = datetime(year, month + 1, 1, tzinfo=IST)

    return start, end

def parse_question(question):
    metric = find_metric(question)
    region = find_region(question)
    product = find_product(question)
    customer = find_customer(question)
    status = find_status(question)

    start_date = None
    end_date = None

    month = find_month(question)

    if month:
        start_date, end_date = month_range(*month)

    return {
        "metric": metric,
        "region": region,
        "product": product,
        "customer": customer,
        "start_date": start_date,
        "end_date": end_date,
        "status": status,
    }

def find_comparison(question):
    question_lower = question.lower()

    if any(word in question_lower for word in [
        "highest",
        "most",
        "maximum",
        "max",
        "largest",
        "top",
    ]):
        return "highest"

    if any(word in question_lower for word in [
        "lowest",
        "least",
        "minimum",
        "min",
        "smallest",
    ]):
        return "lowest"

    return None

def find_group_by(question):
    question_lower = question.lower()

    if "product" in question_lower:
        return "product"

    if "region" in question_lower:
        return "region"

    if "customer" in question_lower:
        return "customer"

    return None

def find_best_group(question, orders, rates):
    query = parse_question(question)

    comparison = find_comparison(question)
    group_by = find_group_by(question)
    metric = query["metric"]

    if not comparison or not group_by or not metric:
        return None

    filtered = filter_orders(
        orders,
        region=query["region"],
        product=query["product"],
        customer=query["customer"],
        start_date=query["start_date"],
        end_date=query["end_date"],
    )

    if query["status"]:
        filtered = [
            order
            for order in filtered
            if order["status"] == query["status"]
        ]

    if metric == "revenue":
        totals = group_revenue_by(filtered, rates, group_by)

    elif metric == "refunds":
        totals = group_refunds_by(filtered, rates, group_by)

    else:
        return None

    if not totals:
        return None

    if comparison == "highest":
        return max(totals, key=totals.get)

    return min(totals, key=totals.get)
def answer_question(question, orders, rates):
    query = parse_question(question)

    comparison_answer = find_best_group(question, orders, rates)

    if comparison_answer is not None:
        return comparison_answer

    if query["metric"] == "average":
        filtered = filter_orders(
            orders,
            region=query["region"],
            product=query["product"],
            customer=query["customer"],
            start_date=query["start_date"],
            end_date=query["end_date"],
        )

        # Average paid order value
        paid_orders = [
            order for order in filtered
            if order["status"] == "paid"
        ]

        if not paid_orders:
            return 0

        revenue = calculate_revenue(paid_orders, rates)

        return round(revenue / len(paid_orders), 2)

    if query["metric"] == "count":
        filtered = filter_orders(
            orders,
            region=query["region"],
            product=query["product"],
            customer=query["customer"],
            start_date=query["start_date"],
            end_date=query["end_date"],
        )

        if query["status"]:
            filtered = [
                order
                for order in filtered
                if order["status"] == query["status"]
            ]

        question_lower = question.lower()

        is_distinct_customer_count = (
            "customer" in question_lower
            and any(
                word in question_lower
                for word in ["distinct", "different", "unique"]
            )
        )
        
        if is_distinct_customer_count:
            return len(set(order["customer"] for order in filtered))

        return len(filtered)

    if query["metric"] is None:
        raise ValueError("Could not determine what the question is asking")

    filtered = filter_orders(
        orders,
        region=query["region"],
        product=query["product"],
        customer=query["customer"],
        start_date=query["start_date"],
        end_date=query["end_date"],
    )

    if query["metric"] == "revenue":
        answer = calculate_revenue(filtered, rates)

    elif query["metric"] == "refunds":
        answer = calculate_refunds(filtered, rates)

    else:
        raise ValueError(f"Unsupported metric: {query['metric']}")

    return round(answer, 2)

def find_customer(question):
    match = re.search(r"\bC\d+\b", question, re.IGNORECASE)

    if match:
        return match.group(0).upper()

    return None

def find_metric(question):
    question_lower = question.lower()
    if any(phrase in question_lower for phrase in [
        "average",
        "avg",
        "mean",
    ]):
        return "average"

    
    if any(phrase in question_lower for phrase in [
        "how many",
        "number of",
        "count of",
        "count",
    ]):
        return "count"

    if any(word in question_lower for word in [
        "refund",
        "refunded",
        "refunds",
    ]):
        return "refunds"

    if any(word in question_lower for word in [
        "revenue",
        "sales",
        "sold",
        "made",
        "earn",
        "earned",
        "generate",
        "generated",
    ]):
        return "revenue"

    return None


def find_status(question):
    question_lower = question.lower()

    if "paid" in question_lower:
        return "paid"

    if "refunded" in question_lower or "refund" in question_lower:
        return "refunded"

    if "void" in question_lower or "voided" in question_lower:
        return "void"

    return None

#TEST
