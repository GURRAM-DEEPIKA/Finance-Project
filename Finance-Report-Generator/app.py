import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from fpdf import FPDF
import os

st.set_page_config(page_title="Finance Report Generator", layout="wide")
st.title("📊 Finance Report Generator")

# ===== Finance Agent Class =====
class FinanceAgent:
    def __init__(self, dataframe):
        self.data = dataframe
        self.summary = {}

    def calculate_summary(self):
        total_revenue = self.data['Revenue'].sum()
        total_expenses = self.data['Expenses'].sum()
        net_profit = total_revenue - total_expenses
        profit_margin = (net_profit / total_revenue) * 100 if total_revenue else 0

        self.summary = {
            'Total Revenue': total_revenue,
            'Total Expenses': total_expenses,
            'Net Profit': net_profit,
            'Profit Margin (%)': profit_margin
        }
        return self.summary

    def generate_charts(self):
        # Revenue & Expenses over time
        plt.figure(figsize=(8,5))
        monthly = self.data.groupby('Date')[['Revenue','Expenses']].sum().reset_index()
        sns.lineplot(data=monthly, x='Date', y='Revenue', marker='o', label='Revenue')
        sns.lineplot(data=monthly, x='Date', y='Expenses', marker='o', label='Expenses')
        plt.title("Revenue & Expenses Over Time")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("revenue_expenses.png")
        plt.close()

        # Department-wise Profit
        dept = self.data.groupby('Department')[['Revenue','Expenses']].sum()
        dept['Profit'] = dept['Revenue'] - dept['Expenses']

        plt.figure(figsize=(8,5))
        dept['Profit'].plot(kind='bar')
        plt.title("Profit by Department")
        plt.ylabel("Profit")
        plt.tight_layout()
        plt.savefig("profit_by_dept.png")
        plt.close()

    def generate_pdf_report(self, output_file="Finance_Report.pdf"):
        self.calculate_summary()
        self.generate_charts()

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "Finance Report", ln=True, align='C')

        pdf.ln(10)
        pdf.set_font("Arial", '', 12)
        for k, v in self.summary.items():
            pdf.cell(0, 10, f"{k}: ${v:,.2f}", ln=True)

        pdf.ln(5)
        pdf.cell(0, 10, "Revenue & Expenses Over Time", ln=True)
        pdf.image("revenue_expenses.png", w=170)

        pdf.ln(5)
        pdf.cell(0, 10, "Profit by Department", ln=True)
        pdf.image("profit_by_dept.png", w=170)

        pdf.output(output_file)
        return output_file


# ===== Upload CSV =====
uploaded_file = st.file_uploader("Upload Financial CSV File", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file, parse_dates=['Date'])

    st.subheader("📄 Financial Data")
    st.dataframe(df)

    agent = FinanceAgent(df)

    # ===== Summary =====
    summary = agent.calculate_summary()

    st.subheader("📈 Summary Metrics")
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Revenue", f"${summary['Total Revenue']:,.2f}")
    col2.metric("Total Expenses", f"${summary['Total Expenses']:,.2f}")
    col3.metric("Net Profit", f"${summary['Net Profit']:,.2f}")
    col4.metric("Profit Margin", f"{summary['Profit Margin (%)']:.2f}%")

    # ===== Charts =====
    st.subheader("📊 Visual Analysis")

    agent.generate_charts()

    col1, col2 = st.columns(2)
    col1.image("revenue_expenses.png", caption="Revenue & Expenses Over Time")
    col2.image("profit_by_dept.png", caption="Profit by Department")

    # ===== Generate PDF =====
    st.subheader("📄 Generate Finance Report")

    if st.button("Generate PDF Report"):
        pdf_path = agent.generate_pdf_report()

        with open(pdf_path, "rb") as f:
            st.download_button(
                label="📥 Download Finance Report",
                data=f,
                file_name="Finance_Report.pdf",
                mime="application/pdf"
            )

else:
    st.info("⬆️ Upload a CSV file with Date, Department, Revenue, Expenses columns")

