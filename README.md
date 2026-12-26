# 💰 Expense Tracker – AI-Powered Expense Manager

An interactive expense management application built using Python and Streamlit. It helps users record expenses, categorize transactions, monitor monthly spending, manage budgets, and understand their spending habits.

## 🚀 Features

- **Interactive Dashboard:** View total expenses, monthly spending, and financial summaries.
- **Add Expenses:** Record daily expenses with descriptions, amounts, dates, and categories.
- **ML-Based Categorization:** Predict expense categories using a Naive Bayes classifier.
- **Transaction Management:** View, search, and delete expense records.
- **Budget Tracking:** Set monthly budgets and monitor spending.
- **AI Spending Recommendations:** Get personalized spending suggestions based on expense patterns.
- **Anomaly Detection:** Identify unusually high expenses using statistical analysis.
- **Downloadable Reports:** Export expense reports in CSV, Excel, and PDF formats.
- **Data Visualization:** Understand spending patterns through interactive charts.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Web application interface |
| SQLite | Database management |
| Pandas | Data processing |
| Plotly | Interactive charts |
| Scikit-learn concepts | Machine learning implementation |
| Naive Bayes | Expense category classification |
| OpenPyXL | Excel report generation |
| ReportLab | PDF report generation |

## 📂 Project Structure

```text
Expense-Tracker/
│
├── app.py
├── database.py
├── ml_model.py
├── train_model.py
├── anomaly_detection.py
├── recommendations.py
├── reports.py
│
├── data/
│   └── expenses_dataset.csv
│
├── models/
│   └── expense_classifier.json
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Ashrafuddinsha/Expense-Tracker.git
```

### 2. Open the project folder

```bash
cd Expense-Tracker
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 🧠 Machine Learning

The project uses a Naive Bayes classifier to predict expense categories based on transaction descriptions.

It also includes statistical anomaly detection to identify unusual spending patterns.

## 🎯 Project Objective

The main objective is to help users manage their personal finances effectively by tracking expenses, understanding spending habits, monitoring budgets, and making better financial decisions.

## 👨‍💻 Developed By

**Shaik Ashrafuddinsha**

AI & ML Student

GitHub: [Ashrafuddinsha](https://github.com/Ashrafuddinsha)

---

⭐ If you find this project useful, consider giving it a star!
