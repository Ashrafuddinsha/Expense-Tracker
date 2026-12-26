
import pandas as pd
from datetime import date


def generate_recommendations(
    expenses_df,
    monthly_budget=0,
    category_budgets=None
):
    recommendations = []

    if expenses_df.empty:
        return [
            {
                "type": "info",
                "title": "No expense data",
                "message": "Add some expenses so the system can analyze your spending."
            }
        ]

    df = expenses_df.copy()

    df["date"] = pd.to_datetime(df["date"])
    df["amount"] = pd.to_numeric(df["amount"])

    current_month = date.today().strftime("%Y-%m")

    current_df = df[
        df["date"].dt.strftime("%Y-%m") == current_month
    ]

    if current_df.empty:
        return [
            {
                "type": "info",
                "title": "No expenses this month",
                "message": "Add expenses for this month to receive current spending recommendations."
            }
        ]

    # MONTHLY SPENDING ANALYSIS

    total_spent = float(current_df["amount"].sum())

    if monthly_budget > 0:

        percentage = (total_spent / monthly_budget) * 100

        if percentage >= 100:
            recommendations.append({
                "type": "danger",
                "title": "Monthly budget exceeded",
                "message": (
                    f"You have spent ₹{total_spent:,.2f} "
                    f"against your ₹{monthly_budget:,.2f} budget. "
                    "Review non-essential purchases and avoid unnecessary spending."
                )
            })

        elif percentage >= 80:
            recommendations.append({
                "type": "warning",
                "title": "Monthly budget warning",
                "message": (
                    f"You have used {percentage:.1f}% of your monthly budget. "
                    "Try to limit optional expenses for the rest of the month."
                )
            })

        else:
            recommendations.append({
                "type": "success",
                "title": "Monthly budget under control",
                "message": (
                    f"You have used {percentage:.1f}% of your monthly budget. "
                    "Continue monitoring your expenses."
                )
            })

    else:
        recommendations.append({
            "type": "info",
            "title": "Set a monthly budget",
            "message": (
                "Set a monthly budget to receive personalized "
                "budget alerts and spending recommendations."
            )
        })

    # CATEGORY ANALYSIS

    category_totals = (
        current_df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    highest_category = category_totals.index[0]
    highest_amount = float(category_totals.iloc[0])

    category_share = (highest_amount / total_spent) * 100

    recommendations.append({
        "type": "info",
        "title": "Highest spending category",
        "message": (
            f"{highest_category} is your highest spending category "
            f"at ₹{highest_amount:,.2f}, which represents "
            f"{category_share:.1f}% of this month's expenses."
        )
    })

    if category_share >= 50:
        recommendations.append({
            "type": "warning",
            "title": "Concentrated spending",
            "message": (
                f"More than half of your spending is in {highest_category}. "
                "Review these transactions to identify possible savings."
            )
        })

    # CATEGORY BUDGET ANALYSIS

    if category_budgets is not None and not category_budgets.empty:

        for _, budget_row in category_budgets.iterrows():

            category = budget_row["category"]
            budget = float(budget_row["amount"])

            spent = float(
                current_df.loc[
                    current_df["category"] == category,
                    "amount"
                ].sum()
            )

            if budget <= 0:
                continue

            usage = (spent / budget) * 100

            if usage >= 100:
                recommendations.append({
                    "type": "danger",
                    "title": f"{category} budget exceeded",
                    "message": (
                        f"You spent ₹{spent:,.2f} against your "
                        f"₹{budget:,.2f} {category} budget. "
                        "Reduce optional spending in this category."
                    )
                })

            elif usage >= 80:
                recommendations.append({
                    "type": "warning",
                    "title": f"{category} budget almost used",
                    "message": (
                        f"You have used {usage:.1f}% of your "
                        f"{category} budget. Monitor further purchases."
                    )
                })

    # PREVIOUS MONTH COMPARISON

    current_period = pd.Period(current_month, freq="M")
    previous_month = str(current_period - 1)

    previous_df = df[
        df["date"].dt.strftime("%Y-%m") == previous_month
    ]

    if not previous_df.empty:

        previous_total = float(previous_df["amount"].sum())

        if previous_total > 0:

            difference = total_spent - previous_total
            change = (difference / previous_total) * 100

            if change > 10:
                recommendations.append({
                    "type": "warning",
                    "title": "Spending increased",
                    "message": (
                        f"Your spending is {change:.1f}% higher "
                        "than last month. Review recent purchases "
                        "to understand the increase."
                    )
                })

            elif change < -10:
                recommendations.append({
                    "type": "success",
                    "title": "Good spending improvement",
                    "message": (
                        f"Your spending is {abs(change):.1f}% lower "
                        "than last month. Keep maintaining this progress."
                    )
                })

            else:
                recommendations.append({
                    "type": "success",
                    "title": "Spending is relatively stable",
                    "message": (
                        "Your spending is close to last month's level."
                    )
                })

    else:

        recommendations.append({
            "type": "info",
            "title": "Build your spending history",
            "message": (
                "Record expenses for another month to enable "
                "month-to-month spending comparisons."
            )
        })

    return recommendations
