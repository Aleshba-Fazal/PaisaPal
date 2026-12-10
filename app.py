import json
from pathlib import Path
from datetime import date, datetime
import pandas as pd
import streamlit as st

DATA_FILE = Path("paisapal_data.json")
CATEGORIES = ["Food", "Transport", "Education", "Mobile/Internet", "Shopping", "Health", "Entertainment", "Other"]

st.set_page_config(page_title="PaisaPal | Student Budget Coach", page_icon="💸", layout="wide")

# ---------- Data helpers ----------
def load_data():
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {"budget": 10000, "expenses": []}
        except (json.JSONDecodeError, OSError):
            return {"budget": 10000, "expenses": []}
    return {"budget": 10000, "expenses": []}

def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def money(amount):
    return f"Rs. {amount:,.0f}"

def get_month_expenses(expenses, month):
    return [e for e in expenses if e.get("date", "").startswith(month)]

if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data
expenses = data.setdefault("expenses", [])
today = date.today()
month_key = today.strftime("%Y-%m")
monthly = get_month_expenses(expenses, month_key)
spent = sum(float(e["amount"]) for e in monthly)
budget = float(data.get("budget", 10000))
remaining = budget - spent
savings_rate = max(0, (remaining / budget * 100)) if budget > 0 else 0

# ---------- Styling ----------
st.markdown("""
<style>
    .stApp {background: linear-gradient(135deg, #f5f8ff 0%, #eef5f2 100%);}
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1250px;}
    .hero {padding: 25px 28px; border-radius: 20px; color: white;
           background: linear-gradient(110deg, #123b52, #167d78); margin-bottom: 18px;}
    .hero h1 {font-size: 2.35rem; margin: 0;}
    .hero p {font-size: 1rem; opacity: .9; margin: 6px 0 0;}
    div[data-testid="stMetric"] {background: white; padding: 16px 18px; border-radius: 15px;
           border: 1px solid #e5ecef; box-shadow: 0 3px 12px rgba(20,50,60,.05);}
    .tip {background: #fff8df; border-left: 5px solid #e6b83f; padding: 14px 16px;
          border-radius: 9px; color: #4e421e; margin: 8px 0;}
    .good {background: #e7f6ee; border-left: 5px solid #279765; padding: 14px 16px;
           border-radius: 9px; color: #174d36; margin: 8px 0;}
    h2, h3 {color: #163b4c;}
    [data-testid="stSidebar"] {background: #eaf1f4;}
</style>
""", unsafe_allow_html=True)

# ---------- Sidebar ----------
st.sidebar.markdown("## 💸 PaisaPal")
st.sidebar.caption("Your student money companion")
page = st.sidebar.radio("Navigate", ["Dashboard", "Add Expense", "My Transactions", "Smart Insights", "Budget Settings"])
st.sidebar.divider()
st.sidebar.caption("Built with Python • Streamlit • Pandas")
st.sidebar.caption("Your records are stored locally in paisapal_data.json.")

# ---------- Header ----------
st.markdown("""
<div class="hero">
  <h1>💸 PaisaPal</h1>
  <p>Spend wisely. Save confidently. Make your student budget work for you.</p>
</div>
""", unsafe_allow_html=True)

if page == "Dashboard":
    st.subheader(f"Your money overview · {today.strftime('%B %Y')}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Monthly budget", money(budget))
    c2.metric("Total spent", money(spent), delta=f"{(spent / budget * 100):.1f}% of budget" if budget else None, delta_color="inverse")
    c3.metric("Money remaining", money(remaining), delta="Within budget" if remaining >= 0 else "Over budget", delta_color="normal" if remaining >= 0 else "inverse")
    c4.metric("Transactions", len(monthly))

    st.markdown("### Budget progress")
    progress = min(spent / budget, 1.0) if budget > 0 else 0
    st.progress(progress)
    st.caption(f"{money(spent)} used out of {money(budget)} ({spent / budget * 100:.1f}%)" if budget else "Set a budget to see progress.")
    if remaining < 0:
        st.error(f"You are {money(abs(remaining))} over your monthly budget. Review your expenses.")
    elif budget and spent >= budget * .8:
        st.warning("You have used at least 80% of your budget. Slow down on non-essential spending.")
    else:
        st.success("Great! Your spending is currently within your budget.")

    left, right = st.columns([1.15, 1])
    with left:
        st.markdown("### Spending by category")
        if monthly:
            df = pd.DataFrame(monthly)
            category_data = df.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
            st.bar_chart(category_data.set_index("category"), height=280)
        else:
            st.info("No expenses this month yet. Add your first expense to see your chart.")
    with right:
        st.markdown("### Recent expenses")
        if monthly:
            recent = sorted(monthly, key=lambda x: (x["date"], x.get("created_at", "")), reverse=True)[:5]
            for item in recent:
                st.write(f"**{item['title']}** · {item['category']}")
                st.caption(f"{item['date']}  |  {money(float(item['amount']))}")
                st.divider()
        else:
            st.info("Your recent transactions will appear here.")

elif page == "Add Expense":
    st.subheader("Record a new expense")
    st.write("Enter what you spent. PaisaPal will update your dashboard automatically.")
    with st.form("expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Expense name", placeholder="e.g. Lunch at university")
            amount = st.number_input("Amount (PKR)", min_value=1, max_value=1000000, value=200, step=50)
            category = st.selectbox("Category", CATEGORIES)
        with col2:
            expense_date = st.date_input("Date", value=today, max_value=today)
            note = st.text_input("Note (optional)", placeholder="e.g. With classmates")
        submitted = st.form_submit_button("➕ Save expense", use_container_width=True)
        if submitted:
            if not title.strip():
                st.error("Please enter an expense name.")
            else:
                new_expense = {
                    "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
                    "title": title.strip(),
                    "amount": int(amount),
                    "category": category,
                    "date": expense_date.isoformat(),
                    "note": note.strip(),
                    "created_at": datetime.now().isoformat(timespec="seconds")
                }
                expenses.append(new_expense)
                save_data(data)
                st.success("Expense saved successfully!")
                st.rerun()

elif page == "My Transactions":
    st.subheader("Your expense history")
    if expenses:
        df = pd.DataFrame(expenses)
        df["date"] = pd.to_datetime(df["date"])
        col1, col2 = st.columns(2)
        with col1:
            selected_month = st.selectbox("Filter by month", ["All months"] + sorted(df["date"].dt.strftime("%Y-%m").unique().tolist(), reverse=True))
        with col2:
            selected_category = st.selectbox("Filter by category", ["All categories"] + CATEGORIES)
        filtered = df.copy()
        if selected_month != "All months":
            filtered = filtered[filtered["date"].dt.strftime("%Y-%m") == selected_month]
        if selected_category != "All categories":
            filtered = filtered[filtered["category"] == selected_category]
        st.metric("Filtered spending", money(filtered["amount"].sum()))
        display = filtered.sort_values("date", ascending=False).copy()
        display["date"] = display["date"].dt.strftime("%d %b %Y")
        display["amount"] = display["amount"].apply(money)
        st.dataframe(display[["date", "title", "category", "amount", "note"]], use_container_width=True, hide_index=True)
        csv = filtered.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download transactions as CSV", csv, "paisapal_transactions.csv", "text/csv")
        st.divider()
        st.markdown("### Remove a transaction")
        options = {f"{e['date']} · {e['title']} · {money(float(e['amount']))}": e["id"] for e in expenses}
        choice = st.selectbox("Choose an expense to delete", list(options.keys()))
        if st.button("Delete selected expense", type="secondary"):
            data["expenses"] = [e for e in expenses if e["id"] != options[choice]]
            save_data(data)
            st.session_state.data = data
            st.success("Transaction deleted.")
            st.rerun()
    else:
        st.info("No transactions yet. Go to Add Expense to record your first one.")

elif page == "Smart Insights":
    st.subheader("Smart saving insights")
    if not monthly:
        st.info("Add a few expenses this month to unlock your personalized insights.")
    else:
        df = pd.DataFrame(monthly)
        category_totals = df.groupby("category")["amount"].sum().sort_values(ascending=False)
        top_category = category_totals.index[0]
        top_amount = float(category_totals.iloc[0])
        share = top_amount / spent * 100 if spent else 0
        st.markdown(f'<div class="tip"><b>Biggest spending area:</b> {top_category} accounts for {share:.1f}% of your spending ({money(top_amount)}).</div>', unsafe_allow_html=True)
        if remaining < 0:
            st.markdown(f'<div class="tip"><b>Budget alert:</b> You have exceeded your budget by {money(abs(remaining))}. Try reducing optional purchases.</div>', unsafe_allow_html=True)
        elif budget and remaining < budget * .2:
            st.markdown(f'<div class="tip"><b>Careful:</b> Only {money(remaining)} remains. Prioritize transport, food and study needs.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="good"><b>Good progress:</b> You still have {money(remaining)} available this month.</div>', unsafe_allow_html=True)
        st.markdown("### Your saving suggestions")
        suggestions = {
            "Food": "Plan meals and carry water or a snack from home to reduce frequent small purchases.",
            "Transport": "Compare shared rides or combine errands when it is safe and practical.",
            "Education": "Compare prices for books and supplies, and consider borrowing items you only need temporarily.",
            "Mobile/Internet": "Check whether a package matches your actual data and call usage.",
            "Shopping": "Wait 24 hours before buying non-essential items.",
            "Health": "Keep necessary health spending a priority; look for affordable options without compromising care.",
            "Entertainment": "Set a weekly entertainment limit and choose free campus activities.",
            "Other": "Add a short note to each expense so you can identify what can be reduced."
        }
        st.write(suggestions.get(top_category, "Review your largest expenses and set a realistic limit."))
        st.markdown("### Category breakdown")
        breakdown = category_totals.reset_index()
        breakdown.columns = ["Category", "Amount"]
        breakdown["Share"] = (breakdown["Amount"] / spent * 100).round(1).astype(str) + "%"
        st.dataframe(breakdown, use_container_width=True, hide_index=True)

elif page == "Budget Settings":
    st.subheader("Set your monthly budget")
    st.write("Choose an amount you can realistically spend in one month.")
    with st.form("budget_form"):
        new_budget = st.number_input("Monthly budget (PKR)", min_value=500, max_value=10000000, value=int(budget), step=500)
        save_budget = st.form_submit_button("Save monthly budget", use_container_width=True)
        if save_budget:
            data["budget"] = int(new_budget)
            save_data(data)
            st.session_state.data = data
            st.success(f"Your monthly budget is now {money(new_budget)}.")
            st.rerun()
    st.caption("Tip: Start with your actual pocket money, then subtract fixed costs such as transport and mobile packages.")

st.divider()
st.caption("PaisaPal is an educational budgeting tool. It does not connect to bank accounts or provide financial advice.")
