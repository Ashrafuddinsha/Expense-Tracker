
import pandas as pd


def detect_unusual_expense(amount, previous_expenses):

    if len(previous_expenses) < 5:
        return False, None

    expenses = pd.Series(previous_expenses, dtype="float64")

    q1 = expenses.quantile(0.25)
    q3 = expenses.quantile(0.75)

    iqr = q3 - q1

    upper_limit = q3 + (1.5 * iqr)

    if amount > upper_limit:
        return True, round(upper_limit, 2)

    return False, round(upper_limit, 2)

