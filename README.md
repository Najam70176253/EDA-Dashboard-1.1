# Traffic Stop EDA Dashboard

An exploratory data analysis dashboard for the [Stanford Open Policing Project](https://openpolicing.stanford.edu/) dataset.

## How to Use

1. Download any city CSV from the Stanford Open Policing Project
2. Open the dashboard
3. Upload the CSV using the sidebar uploader
4. Explore charts across tabs: Overview, Race Analysis, Time Analysis, Stop Reasons, Gender, Raw Data

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy

This repo is ready to deploy on [Streamlit Cloud](https://streamlit.io/cloud).
- Connect your GitHub repo
- Set `app.py` as the main file
- Deploy — no extra config needed
