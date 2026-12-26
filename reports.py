
import pandas as pd
from io import BytesIO
from datetime import date
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet


def generate_csv(expenses):
    df = expenses.copy()
    return df.to_csv(index=False).encode("utf-8")


def generate_excel(expenses):
    df = expenses.copy()
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Transactions", index=False)

        if not df.empty:
            summary = (
                df.groupby("category")["amount"]
                .sum()
                .reset_index()
            )
            summary.to_excel(
                writer, sheet_name="Category Summary", index=False
            )

    output.seek(0)
    return output.getvalue()


def generate_pdf(expenses, monthly_budget=0):
    df = expenses.copy()
    output = BytesIO()

    doc = SimpleDocTemplate(output, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("Personal Expense Report", styles["Title"])
    )
    elements.append(
        Paragraph(f"Generated on: {date.today()}", styles["Normal"])
    )
    elements.append(Spacer(1, 20))

    if df.empty:
        elements.append(
            Paragraph("No expense transactions available.", styles["Normal"])
        )
    else:
        df["amount"] = pd.to_numeric(df["amount"])
        total = float(df["amount"].sum())

        current_month = date.today().strftime("%Y-%m")
        month_df = df[
            pd.to_datetime(df["date"]).dt.strftime("%Y-%m")
            == current_month
        ]
        month_total = float(month_df["amount"].sum())

        elements.append(
            Paragraph(f"Total Recorded Expenses: Rs. {total:,.2f}", styles["Heading2"])
        )
        elements.append(
            Paragraph(f"This Month's Expenses: Rs. {month_total:,.2f}", styles["Normal"])
        )
        elements.append(Spacer(1, 12))

        if monthly_budget > 0:
            remaining = monthly_budget - month_total
            status = "Within budget" if remaining >= 0 else "Budget exceeded"
            elements.append(
                Paragraph(
                    f"Monthly Budget: Rs. {monthly_budget:,.2f}",
                    styles["Normal"]
                )
            )
            elements.append(
                Paragraph(
                    f"Budget Status: {status} (Rs. {abs(remaining):,.2f})",
                    styles["Normal"]
                )
            )
            elements.append(Spacer(1, 12))

        elements.append(
            Paragraph("Category-wise Spending", styles["Heading2"])
        )

        summary = (
            df.groupby("category")["amount"]
            .sum()
            .reset_index()
            .sort_values("amount", ascending=False)
        )

        table_data = [["Category", "Amount (Rs.)"]]
        for _, row in summary.iterrows():
            table_data.append([
                str(row["category"]),
                f'{row["amount"]:,.2f}'
            ])

        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 16))

        elements.append(
            Paragraph("Recent Transactions", styles["Heading2"])
        )

        transaction_data = [["Date", "Category", "Description", "Amount"]]
        for _, row in df.tail(15).iterrows():
            transaction_data.append([
                str(row["date"]),
                str(row["category"]),
                str(row["description"])[:35],
                f'{row["amount"]:,.2f}'
            ])

        transaction_table = Table(
            transaction_data, repeatRows=1,
            colWidths=[75, 85, 220, 75]
        )
        transaction_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172B4D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        elements.append(transaction_table)

    doc.build(elements)
    output.seek(0)
    return output.getvalue()
