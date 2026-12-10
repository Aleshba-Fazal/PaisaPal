# PaisaPal – Smart Student Budget & Savings Assistant

A Python mini-project for tracking student expenses in Pakistani rupees (PKR).

## Features
- Monthly budget and spending dashboard
- Add and delete expenses
- Categories and month filters
- Spending charts and smart saving suggestions
- CSV export
- Local data storage in `paisapal_data.json`

## Run on your computer
1. Install Python 3.9 or newer.
2. Open a terminal in this folder.
3. Install requirements:
   `pip install -r requirements.txt`
4. Start the app:
   `streamlit run app.py`
5. A browser tab will open with PaisaPal.

## Run in Google Colab
You can run Streamlit in Colab using a tunnel, but local computer use is easier for a live presentation. If your instructor requires Colab, ask for the Colab-specific setup steps.

## Demo plan (2 minutes)
1. Open Dashboard and explain the monthly budget.
2. Add sample expenses: lunch Rs. 350, transport Rs. 200, notebooks Rs. 500.
3. Return to Dashboard and show updated totals and category chart.
4. Open Smart Insights to show the saving recommendation.
5. Open Transactions and download the CSV report.

## Important
The app saves records in `paisapal_data.json` in the folder where Streamlit is started. Keep this file with your project if you want to keep your records.
