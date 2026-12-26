
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
import database

from ml_model import predict_category
from anomaly_detection import detect_unusual_expense
from recommendations import generate_recommendations
from reports import generate_csv, generate_excel, generate_pdf


st.set_page_config(
    page_title="Expense Manager",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

database.create_table()


# ==========================
# PROFESSIONAL LIGHT THEME
# ==========================

st.markdown("""
<style>
.stApp {
    background-color: #F3F6FC !important;
    color: #172B4D !important;
}

header[data-testid="stHeader"] {
    background-color: #F3F6FC !important;
}

[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid #E2E8F0;
}

[data-testid="stSidebar"] * {
    color: #172B4D !important;
}

h1, h2, h3, h4 {
    color: #172B4D !important;
    font-weight: 700;
}

p, label {
    color: #475569;
}

.metric-card {
    background-color: #FFFFFF;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #E2E8F0;
    box-shadow: 0px 4px 15px rgba(30, 64, 175, 0.06);
    min-height: 130px;
}

.metric-label {
    color: #64748B !important;
    font-size: 14px;
}

.metric-value {
    color: #172B4D !important;
    font-size: 28px;
    font-weight: 700;
    margin-top: 10px;
}

.metric-icon {
    font-size: 24px;
}

.stButton > button {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border-radius: 9px;
    border: none;
    font-weight: 600;
    padding: 9px 18px;
}

.stButton > button:hover {
    background-color: #1D4ED8 !important;
    color: #FFFFFF !important;
}

[data-testid="stDataFrame"] {
    background-color: #FFFFFF !important;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
}

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    background-color: #FFFFFF !important;
    color: #172B4D !important;
}

[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #172B4D !important;
}

[data-testid="stForm"] {
    background-color: #FFFFFF;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #E2E8F0;
}

/* Sidebar menu cards */
[data-testid="stSidebar"] [data-testid="stButton"] > button {
    min-height: 54px;
    width: 100%;
    text-align: left;
    justify-content: flex-start;
    background: #F8FAFC !important;
    color: #172B4D !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    margin: 4px 0 !important;
    font-size: 15px;
    font-weight: 600;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
}
[data-testid="stSidebar"] [data-testid="stButton"] > button:hover {
    background: #EAF1FF !important;
    border-color: #2563EB !important;
    color: #1D4ED8 !important;
    transform: translateY(-1px);
}

/* Small brand mark in the app header */
.brand-bar {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    margin: -12px 0 10px 0;
}
.brand-logo {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 8px 14px;
    box-shadow: 0 3px 12px rgba(30, 64, 175, 0.07);
    color: #172B4D;
    font-weight: 700;
    letter-spacing: 0.2px;
}
.brand-symbol {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #2563EB, #60A5FA);
    color: white;
    font-size: 19px;
}
</style>
""", unsafe_allow_html=True)


# ==========================
# CATEGORIES
# ==========================

categories = [
    "Food",
    "Travel",
    "Shopping",
    "Education",
    "Bills",
    "Entertainment",
    "Healthcare",
    "Other"
]


# ==========================
# SIDEBAR NAVIGATION
# ==========================

menu_items = [
    ("Dashboard", "🏠", "dashboard"),
    ("Add Expense", "➕", "add_expense"),
    ("Transactions", "📋", "transactions"),
    ("Smart Budget", "🎯", "smart_budget"),
    ("AI Recommendations", "🤖", "ai_recommendations"),
    ("Download Reports", "📥", "download_reports")
]

if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Dashboard"

st.sidebar.markdown("# 💰 Expense Manager")
st.sidebar.caption("Personal Finance Dashboard")
st.sidebar.divider()
st.sidebar.markdown("**MAIN MENU**")

for menu_label, menu_icon, menu_key in menu_items:
    if st.sidebar.button(
        f"{menu_icon}   {menu_label}",
        key=f"nav_{menu_key}",
        width="stretch"
    ):
        st.session_state["active_page"] = menu_label
        st.rerun()

page = st.session_state["active_page"]

st.sidebar.divider()
st.sidebar.caption("AI-Powered Expense Management")
st.sidebar.caption("Version 3.1")

# Compact brand logo at the top-right of the application
st.markdown(
    """
    <div class="brand-bar">
        <div class="brand-logo">
            <div class="brand-symbol">₹</div>
            <span>EXPENSE MANAGER</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

df = database.get_expenses()


# ==========================
# DASHBOARD
# ==========================

if page == "Dashboard":

    st.title("Welcome to Expense Manager 👋")

    st.caption(
        "Track your money. Understand your spending. "
        "Make smarter decisions."
    )

    if not df.empty:

        df["date"] = pd.to_datetime(df["date"])

        current_month = date.today().strftime("%Y-%m")

        monthly_df = df[
            df["date"].dt.strftime("%Y-%m") == current_month
        ]

        total_expense = df["amount"].sum()
        monthly_expense = monthly_df["amount"].sum()
        total_transactions = len(df)

        average_expense = (
            total_expense / total_transactions
        )

        st.markdown("### Financial Overview")

        c1, c2, c3, c4 = st.columns(4)

        cards = [
            (c1, "💰", "Total Expenses", f"₹{total_expense:,.2f}"),
            (c2, "📅", "This Month", f"₹{monthly_expense:,.2f}"),
            (c3, "🧾", "Transactions", str(total_transactions)),
            (c4, "📊", "Average Expense", f"₹{average_expense:,.2f}")
        ]

        for col, icon, label, value in cards:

            with col:

                st.markdown(
                    f"""
                    <div class="metric-card">
                        <div class="metric-icon">{icon}</div>
                        <div class="metric-label">{label}</div>
                        <div class="metric-value">{value}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.write("")

        # CATEGORY CHART

        left, right = st.columns(2)

        with left:

            st.markdown("### Category-wise Spending")

            category_data = (
                df.groupby("category")["amount"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                category_data,
                names="category",
                values="amount",
                hole=0.62,
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_layout(
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font_color="#172B4D",
                margin=dict(t=25, b=20, l=10, r=10),
                legend_title_text=""
            )

            st.plotly_chart(fig, width="stretch")

        # MONTHLY CHART

        with right:

            st.markdown("### Monthly Spending")

            monthly_data = df.copy()

            monthly_data["month"] = (
                monthly_data["date"].dt.to_period("M")
            )

            monthly_data = (
                monthly_data.groupby("month")["amount"]
                .sum()
                .reset_index()
                .sort_values("month")
            )

            monthly_data["month"] = (
                monthly_data["month"].astype(str)
            )

            fig2 = px.bar(
                monthly_data,
                x="month",
                y="amount",
                text_auto=".2s",
                color_discrete_sequence=["#3B82F6"]
            )

            fig2.update_layout(
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font_color="#172B4D",
                margin=dict(t=25, b=20, l=10, r=10),
                xaxis_title="Month",
                yaxis_title="Amount (₹)"
            )

            st.plotly_chart(fig2, width="stretch")

        # SMART INSIGHTS

        st.markdown("### 🤖 Smart Spending Insights")

        col1, col2 = st.columns(2)

        category_totals = (
            df.groupby("category")["amount"].sum()
        )

        highest_category = category_totals.idxmax()

        with col1:

            st.info(
                f"Your highest spending category is "
                f"**{highest_category}** "
                f"(₹{category_totals.max():,.2f})."
            )

        with col2:

            highest_transaction = df.loc[
                df["amount"].idxmax()
            ]

            st.info(
                f"Your largest transaction is "
                f"₹{highest_transaction['amount']:,.2f} "
                f"for {highest_transaction['category']}."
            )

        # RECENT TRANSACTIONS

        st.markdown("### Recent Transactions")

        recent_df = (
            df.sort_values("date", ascending=False)
            .head(5)
        )

        st.dataframe(
            recent_df,
            width="stretch",
            hide_index=True
        )

    else:

        st.info(
            "No expenses available. Add your first expense!"
        )


# ==========================
# ADD EXPENSE
# ==========================

elif page == "Add Expense":

    st.title("➕ Add New Expense")

    st.caption(
        "Enter your transaction and let AI suggest its category."
    )

    with st.form("expense_form"):

        expense_date = st.date_input(
            "Expense Date",
            value=date.today()
        )

        description = st.text_input(
            "Expense Description",
            placeholder="Example: Swiggy food order"
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            step=10.0
        )

        submitted = st.form_submit_button(
            "🤖 Predict Category"
        )

        if submitted:

            if not description.strip():

                st.error(
                    "Please enter an expense description."
                )

            else:

                predicted_category, confidence = (
                    predict_category(description)
                )

                st.session_state["predicted_category"] = predicted_category
                st.session_state["confidence"] = confidence
                st.session_state["expense_date"] = expense_date
                st.session_state["description"] = description
                st.session_state["amount"] = amount

    if "predicted_category" in st.session_state:

        predicted_category = (
            st.session_state["predicted_category"]
        )

        st.success(
            f"🤖 AI Predicted Category: {predicted_category}"
        )

        st.write(
            f"Model score: {st.session_state['confidence']}%"
        )

        selected_category = st.selectbox(
            "Confirm or change category",
            categories,
            index=(
                categories.index(predicted_category)
                if predicted_category in categories else 7
            )
        )

        if st.button("💾 Save Expense"):

            previous_df = database.get_expenses()

            if not previous_df.empty:

                previous_expenses = previous_df.loc[
                    previous_df["category"] == selected_category,
                    "amount"
                ].tolist()

            else:

                previous_expenses = []

            is_unusual, upper_limit = (
                detect_unusual_expense(
                    st.session_state["amount"],
                    previous_expenses
                )
            )

            if is_unusual:

                st.warning(
                    f"⚠️ Unusual expense detected! "
                    f"Amount exceeds ₹{upper_limit} "
                    f"for {selected_category}."
                )

            database.add_expense(
                str(st.session_state["expense_date"]),
                selected_category,
                st.session_state["amount"],
                st.session_state["description"]
            )

            st.success(
                "Expense saved successfully!"
            )

            for key in [
                "predicted_category",
                "confidence",
                "expense_date",
                "description",
                "amount"
            ]:

                if key in st.session_state:
                    del st.session_state[key]

            st.rerun()


# ==========================
# TRANSACTIONS
# ==========================

elif page == "Transactions":

    st.title("📋 Transaction History")

    st.caption(
        "View and manage all your recorded expenses."
    )

    if not df.empty:

        search = st.text_input(
            "🔍 Search transactions",
            placeholder="Search by description or category"
        )

        filtered_df = df.copy()

        if search:

            mask = (
                filtered_df["description"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                filtered_df["category"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )
            )

            filtered_df = filtered_df[mask]

        st.dataframe(
            filtered_df,
            width="stretch",
            hide_index=True
        )

        st.divider()

        st.markdown("### Delete Transaction")

        expense_id = st.number_input(
            "Enter Expense ID",
            min_value=1,
            step=1
        )

        if st.button("🗑️ Delete Transaction"):

            if expense_id in df["id"].values:

                database.delete_expense(
                    int(expense_id)
                )

                st.success(
                    "Transaction deleted successfully!"
                )

                st.rerun()

            else:

                st.error(
                    "Expense ID not found."
                )

    else:

        st.info(
            "No transactions recorded yet."
        )


# ==========================
# SMART BUDGET
# ==========================

elif page == "Smart Budget":

    st.title("🎯 Smart Budget Management")

    st.caption(
        "Set spending limits, monitor your expenses "
        "and stay within your budget."
    )

    current_month = date.today().strftime("%Y-%m")

    st.markdown(
        f"### Budget Overview - {date.today().strftime('%B %Y')}"
    )

    # CURRENT MONTH EXPENSES

    if not df.empty:

        budget_df = df.copy()

        budget_df["date"] = pd.to_datetime(
            budget_df["date"]
        )

        month_df = budget_df[
            budget_df["date"].dt.strftime("%Y-%m") == current_month
        ]

        monthly_spent = float(
            month_df["amount"].sum()
        )

    else:

        month_df = pd.DataFrame()
        monthly_spent = 0.0

    # MONTHLY BUDGET SETTING

    st.markdown("### 💰 Set Monthly Budget")

    existing_budget = database.get_monthly_budget(
        current_month
    )

    with st.form("monthly_budget_form"):

        monthly_budget_input = st.number_input(
            "Your total monthly budget (₹)",
            min_value=0.0,
            value=float(existing_budget),
            step=500.0
        )

        monthly_budget_submit = st.form_submit_button(
            "Save Monthly Budget"
        )

        if monthly_budget_submit:

            if monthly_budget_input <= 0:

                st.error(
                    "Please enter a budget greater than zero."
                )

            else:

                database.set_monthly_budget(
                    current_month,
                    monthly_budget_input
                )

                st.success(
                    "Monthly budget saved successfully!"
                )

                st.rerun()

    # MONTHLY BUDGET PROGRESS

    monthly_budget = database.get_monthly_budget(
        current_month
    )

    st.divider()

    st.markdown("### 📊 Monthly Spending Progress")

    if monthly_budget > 0:

        remaining = monthly_budget - monthly_spent

        percentage = (
            monthly_spent / monthly_budget
        ) * 100

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Monthly Budget",
            f"₹{monthly_budget:,.2f}"
        )

        c2.metric(
            "Amount Spent",
            f"₹{monthly_spent:,.2f}"
        )

        c3.metric(
            "Remaining Budget",
            f"₹{remaining:,.2f}"
        )

        st.progress(
            min(percentage / 100, 1.0)
        )

        st.write(
            f"Budget used: **{percentage:.1f}%**"
        )

        if percentage >= 100:

            st.error(
                "🚨 Monthly budget exceeded!"
            )

        elif percentage >= 80:

            st.warning(
                "⚠️ Warning! You have used at least 80% of your budget."
            )

        else:

            st.success(
                "✅ Your spending is within the monthly budget."
            )

    else:

        st.info(
            "Set your monthly budget to start tracking your spending."
        )

    # CATEGORY BUDGET SETTING

    st.divider()

    st.markdown("### 🏷️ Set Category-wise Budget")

    existing_category_budgets = (
        database.get_category_budgets(current_month)
    )

    with st.form("category_budget_form"):

        selected_budget_category = st.selectbox(
            "Select Category",
            categories
        )

        old_category_budget = existing_category_budgets.loc[
            existing_category_budgets["category"] == selected_budget_category,
            "amount"
        ]

        default_category_budget = (
            float(old_category_budget.iloc[0])
            if not old_category_budget.empty else 0.0
        )

        category_budget_input = st.number_input(
            "Category Budget (₹)",
            min_value=0.0,
            value=default_category_budget,
            step=100.0
        )

        category_budget_submit = st.form_submit_button(
            "Save Category Budget"
        )

        if category_budget_submit:

            if category_budget_input <= 0:

                st.error(
                    "Please enter a budget greater than zero."
                )

            else:

                database.set_category_budget(
                    current_month,
                    selected_budget_category,
                    category_budget_input
                )

                st.success(
                    f"{selected_budget_category} budget saved successfully!"
                )

                st.rerun()

    # CATEGORY BUDGET ANALYSIS

    st.divider()

    st.markdown("### 📈 Category Budget Analysis")

    category_budgets = database.get_category_budgets(
        current_month
    )

    if not category_budgets.empty:

        for _, row in category_budgets.iterrows():

            category_name = row["category"]
            category_budget = float(row["amount"])

            if not month_df.empty:

                category_spent = float(
                    month_df.loc[
                        month_df["category"] == category_name,
                        "amount"
                    ].sum()
                )

            else:

                category_spent = 0.0

            category_remaining = (
                category_budget - category_spent
            )

            category_percentage = (
                category_spent / category_budget
            ) * 100

            st.markdown(
                f"**{category_name}**"
            )

            col1, col2, col3 = st.columns(3)

            col1.write(
                f"Budget: ₹{category_budget:,.2f}"
            )

            col2.write(
                f"Spent: ₹{category_spent:,.2f}"
            )

            col3.write(
                f"Remaining: ₹{category_remaining:,.2f}"
            )

            st.progress(
                min(category_percentage / 100, 1.0)
            )

            st.caption(
                f"{category_percentage:.1f}% of category budget used"
            )

            if category_percentage >= 100:

                st.error(
                    f"🚨 {category_name} budget exceeded!"
                )

            elif category_percentage >= 80:

                st.warning(
                    f"⚠️ {category_name} budget is almost used."
                )

            else:

                st.success(
                    f"✅ {category_name} spending is within budget."
                )

            st.divider()

    else:

        st.info(
            "No category budgets set yet. "
            "Set your first category budget above."
        )


# ==========================
# AI RECOMMENDATIONS
# ==========================

elif page == "AI Recommendations":

    st.title("🤖 AI Spending Recommendations")

    st.caption(
        "Understand your spending habits and discover "
        "opportunities to save money."
    )

    current_month = date.today().strftime("%Y-%m")

    monthly_budget = database.get_monthly_budget(
        current_month
    )

    category_budgets = database.get_category_budgets(
        current_month
    )

    recommendations = generate_recommendations(
        df,
        monthly_budget,
        category_budgets
    )

    st.markdown("### 📊 Your Personalized Insights")

    for recommendation in recommendations:

        title = recommendation["title"]
        message = recommendation["message"]
        recommendation_type = recommendation["type"]

        if recommendation_type == "danger":

            st.error(
                f"🚨 **{title}**\n\n{message}"
            )

        elif recommendation_type == "warning":

            st.warning(
                f"⚠️ **{title}**\n\n{message}"
            )

        elif recommendation_type == "success":

            st.success(
                f"✅ **{title}**\n\n{message}"
            )

        else:

            st.info(
                f"💡 **{title}**\n\n{message}"
            )

    st.divider()

    st.caption(
        "Recommendations are generated from your recorded "
        "expenses and saved budgets using rule-based analysis."
    )

# ==========================
# DOWNLOAD REPORTS
# ==========================

elif page == "Download Reports":

    st.title("📥 Download Expense Reports")

    st.caption(
        "Export your transactions and create professional "
        "reports of your spending."
    )

    st.markdown("### Your Expense Data")

    if df.empty:
        st.info(
            "No transactions are available yet. Add expenses "
            "before downloading a report."
        )
    else:
        total_expenses = float(df["amount"].sum())
        transaction_count = len(df)

        current_month = date.today().strftime("%Y-%m")
        report_df = df.copy()
        report_df["date"] = pd.to_datetime(report_df["date"])
        current_month_df = report_df[
            report_df["date"].dt.strftime("%Y-%m") == current_month
        ]
        monthly_spent = float(current_month_df["amount"].sum())
        monthly_budget = database.get_monthly_budget(current_month)

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Expenses", f"₹{total_expenses:,.2f}")
        col2.metric("This Month", f"₹{monthly_spent:,.2f}")
        col3.metric("Transactions", transaction_count)

        st.divider()
        st.markdown("### Choose Your Download")

        csv_data = generate_csv(df)
        excel_data = generate_excel(df)
        pdf_data = generate_pdf(df, monthly_budget)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("#### 📄 CSV Report")
            st.caption("A simple file containing all transactions.")
            st.download_button(
                label="⬇️ Download CSV",
                data=csv_data,
                file_name="expense_transactions.csv",
                mime="text/csv",
                width="stretch"
            )

        with col2:
            st.markdown("#### 📊 Excel Report")
            st.caption("Transactions and category-wise summary.")
            st.download_button(
                label="⬇️ Download Excel",
                data=excel_data,
                file_name="expense_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch"
            )

        with col3:
            st.markdown("#### 📑 PDF Report")
            st.caption("A printable report with spending and budget details.")
            st.download_button(
                label="⬇️ Download PDF",
                data=pdf_data,
                file_name="expense_report.pdf",
                mime="application/pdf",
                width="stretch"
            )

        st.divider()
        st.markdown("### Report Preview")
        st.dataframe(
            df.sort_values("date", ascending=False),
            width="stretch",
            hide_index=True
        )

    st.caption(
        "Reports are generated from the expense transactions "
        "and monthly budget currently saved in your database."
    )




