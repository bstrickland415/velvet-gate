# Velvet Gate — Creator Profile Webapp

Simple Streamlit form that collects the creator questionnaire + optional voice sample.

**No account required** for creators. They just open the link, fill it out, download their files, and send them back.

## Deploy on Streamlit Community Cloud (Free)

1. Go to [https://share.streamlit.io](https://share.streamlit.io)
2. Sign in with the GitHub account that owns this repo
3. Click **New app**
4. Select repository: `bstrickland415/velvet-gate`
5. Main file path: `webapp/app.py`
6. Click **Deploy**

You’ll get a public URL like:
`https://velvet-gate-xxxxx.streamlit.app`

Share that link with creators. They need zero login.

## Local test
```bash
cd webapp
pip install -r requirements.txt
streamlit run app.py
```

## What creators get
- Full questionnaire
- Short voice script to read aloud
- File upload for their recording
- Download of JSON profile + voice file
- Clear “send this back to your operator” instructions
