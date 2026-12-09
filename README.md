# Vehicle depreciation website

Flask site + Python calculator. The page in `static/index.html` calculates in the
browser; `/api/calculate` runs the same formulas in Python (`depreciation.py`) so
a scraper or trained model can plug in later. Formulas are in `FORMULAS.md`.

## Run in VS Code
1. Open this folder (File > Open Folder).
2. Terminal: `python -m venv .venv`, activate it, then `pip install -r requirements.txt`
3. Press F5 (Run website) or run `flask run`, then open http://127.0.0.1:5000

## API example
POST /api/calculate  {"vtype":"car","segment":0,"price":1000000,"year":2023,"month":1,"km":36000,"listed":700000}

## Next steps
- Train a model (XGBoost) on listing data and replace `fair_value()` in `depreciation.py`.
- Make `static/index.html` call the API instead of its built-in JS, so there is one source of truth.
- Add listing-link parsing, after checking each site's terms of use.
