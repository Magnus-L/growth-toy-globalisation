# Growth toy model --- companion to Globalisation Lecture 2

Interactive web app where students explore the Solow-Swan growth model and its
endogenous-growth extensions (Krugman scale effects, cross-country spillover).

Replaces the older Excel-based exercise. Students get a public URL, play with
sliders, and use the hidden-answer reflection prompts to test their understanding.

## Pedagogical structure

1. **How to use** panel (expands by default) --- equations + workflow.
2. **Pre-set scenarios** dropdown --- loads instructive parameter combinations:
   - Baseline Solow--Swan
   - Krugman scale effect
   - Spillover from leader to follower
   - Poverty trap (X vs Y sector divergence)
3. **Two-country sliders** in the sidebar --- savings, capital share, population growth,
   TFP growth, scale parameter, spillover parameter.
4. **Four live charts** --- output, output per worker, capital, growth rate.
5. **Five reflection prompts** with hidden answers (click to expand).

## Run locally

```bash
cd streamlit-growth-toy
pip install -r requirements.txt
streamlit run app.py
```

Open <http://localhost:8501>.

## Deploy to Streamlit Cloud (free)

1. Push this folder to a GitHub repo (e.g. `magnus-lodefalk/growth-toy-globalisation`).
2. Sign in at <https://share.streamlit.io/> with the same GitHub account.
3. Click "New app", select the repo and `app.py`. Streamlit handles the rest.
4. Your app will be at `https://<app-name>.streamlit.app/`.
5. Update Lec 2 slide 23 (Group work) to link to that URL via the `\link{}` macro:

```latex
\link{https://growth-toy.streamlit.app}{interactive growth toy model}
```

Annual maintenance: edit `app.py` in the repo, push --- the app auto-redeploys.

## Files

- `app.py` --- main Streamlit application
- `requirements.txt` --- Python dependencies for Streamlit Cloud
- `README.md` --- this file
