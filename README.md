# 🩺 Medical Expert System — Streamlit Web App

A forward-chaining AI expert system for medical symptom diagnosis, built in Python and deployed with Streamlit.

## 🚀 Deploy on Streamlit Cloud (Free)

### Step 1 — Upload to GitHub

1. Go to [github.com](https://github.com) and sign in (or create a free account)
2. Click **New repository** → name it `medical-expert-system`
3. Upload all files from this folder:
   - `app.py`
   - `knowledge_base.py`
   - `inference_engine.py`
   - `requirements.txt`
   - `README.md`
4. Click **Commit changes**

### Step 2 — Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with your GitHub account
3. Click **New app**
4. Select your repository → branch: `main` → file: `app.py`
5. Click **Deploy** — done! 🎉

Your app will be live at:
```
https://YOUR-USERNAME-medical-expert-system-app-XXXXX.streamlit.app
```

## 🏃 Run Locally

```bash
pip install streamlit
streamlit run app.py
```

## 📁 Project Structure

```
├── app.py              ← Streamlit web application
├── knowledge_base.py   ← Clinical knowledge (symptoms + disease rules)
├── inference_engine.py ← Forward-chaining reasoning engine
├── requirements.txt    ← Python dependencies
└── README.md
```

## ⚠️ Disclaimer

For educational purposes only. Not a substitute for professional medical advice.
