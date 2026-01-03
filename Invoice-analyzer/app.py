import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Invoice Analysis", layout="wide")

st.title("💼 Intelligent Invoice Analysis System")

# ===== Upload CSV =====
uploaded_file = st.file_uploader("Upload Invoice CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["DueDate"] = pd.to_datetime(df["DueDate"])

    st.subheader("📄 Invoice Data")
    st.dataframe(df)

    # ===== KPIs =====
    total_amount = df["Amount"].sum()
    unpaid_amount = df[df["Status"] == "Unpaid"]["Amount"].sum()
    paid_amount = df[df["Status"] == "Paid"]["Amount"].sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("💰 Total Amount", f"₹{total_amount}")
    col2.metric("✅ Paid Amount", f"₹{paid_amount}")
    col3.metric("❌ Unpaid Amount", f"₹{unpaid_amount}")

    # ===== Vendor-wise Analysis =====
    st.subheader("🏢 Vendor-wise Spending")
    vendor_summary = df.groupby("Vendor")["Amount"].sum().reset_index()
    st.bar_chart(vendor_summary.set_index("Vendor"))

    # ===== Overdue Invoices =====
    today = datetime.today()
    overdue = df[(df["DueDate"] < today) & (df["Status"] == "Unpaid")]

    st.subheader("⏰ Overdue Invoices")
    if overdue.empty:
        st.success("No overdue invoices 🎉")
    else:
        st.warning(f"{len(overdue)} overdue invoices found!")
        st.dataframe(overdue)

    # ===== Intelligent Q&A =====
    st.subheader("🤖 Ask the Intelligent Agent")
    question = st.text_input("Ask a question about invoices:")

    if question:
        q = question.lower()

        if "total amount" in q:
            st.write(f"💰 Total invoice amount is ₹{total_amount}")

        elif "unpaid" in q:
            st.write(f"❌ Total unpaid amount is ₹{unpaid_amount}")

        elif "paid" in q:
            st.write(f"✅ Total paid amount is ₹{paid_amount}")

        elif "highest vendor" in q or "top vendor" in q:
            top_vendor = vendor_summary.sort_values(
                by="Amount", ascending=False
            ).iloc[0]
            st.write(f"🏆 Top vendor is {top_vendor['Vendor']} with ₹{top_vendor['Amount']}")

        elif "overdue" in q:
            st.write(f"⏰ There are {len(overdue)} overdue invoices")

        else:
            st.info("🤔 I can answer questions about totals, unpaid, paid, vendors, and overdue invoices.")

else:
    st.info("📂 Please upload an invoice CSV file to begin.")

