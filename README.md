# RecallRadar Streamlit Dashboard

Interactive dashboard based on the RecallRadar Google Colab analysis notebook.

## Run locally

1. Install Python 3.10 or later.
2. Open a terminal in this folder.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

5. Upload `siam_recalls.csv` in the sidebar.

## Deploy free with Streamlit Community Cloud

1. Create a GitHub repository.
2. Upload `app.py` and `requirements.txt`.
3. Open https://share.streamlit.io/ and connect your GitHub repository.
4. Choose `app.py` as the main file and deploy.
5. Upload the SIAM CSV in the app sidebar when it opens.

## Dataset and interpretation

- Expected period: 2012–2026 inclusive.
- 2026 data is partial through 30 September 2026.
- Target recall vehicles are campaign coverage estimates, not confirmed failures or exposure-adjusted reliability rates.
- Missing values are preserved. No imputation is performed.
- Defect-text classification, clustering, predictive modelling, formal outlier detection, and a separate vehicle-class analysis are not implemented.
