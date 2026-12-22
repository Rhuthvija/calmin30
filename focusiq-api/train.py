"""
FocusIQ retraining script (the "data flywheel")
-----------------------------------------------
Pulls every check-in from Supabase, retrains both models, and only saves the
new models if they beat the current ones on the same data.

Run from the focusiq-api/ folder (Colab or your laptop):

    export SUPABASE_URL="https://xxxx.supabase.co"
    export SUPABASE_SERVICE_KEY="..."        # never commit this
    python train.py                         # dry run: just report
    python train.py --save                  # also write new .pkl files if better

Needs: scikit-learn==1.6.1 (must match requirements.txt), pandas, requests, joblib.
"""

import os
import sys
import joblib
import numpy as np
import pandas as pd
import requests
import sklearn
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import LeaveOneOut, KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MIN_ROWS = 30
MIN_NEW = 15                       # need this many app check-ins the current model has never seen
HERE = os.path.dirname(os.path.abspath(__file__))


def load_checkins():
    url = os.environ["SUPABASE_URL"].rstrip("/")
    key = os.environ["SUPABASE_SERVICE_KEY"]
    rows, start, page = [], 0, 1000
    while True:
        r = requests.get(
            f"{url}/rest/v1/checkins",
            params={"select": "*", "order": "id"},
            headers={"apikey": key, "Authorization": f"Bearer {key}",
                     "Range-Unit": "items", "Range": f"{start}-{start + page - 1}"},
            timeout=30,
        )
        r.raise_for_status()
        batch = r.json()
        rows += batch
        if len(batch) < page:
            break
        start += page
    return pd.DataFrame(rows)


def new_model():
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0))


def cv_predict(X, y):
    cv = LeaveOneOut() if len(X) <= 200 else KFold(10, shuffle=True, random_state=0)
    return cross_val_predict(new_model(), X, y, cv=cv)


def main():
    if sklearn.__version__ != "1.6.1":
        sys.exit(f"Use scikit-learn 1.6.1 (you have {sklearn.__version__}), or the live API can't load the models.")

    df = load_checkins()
    print(f"Loaded {len(df)} rows ({(df.source == 'app').sum()} from the app, {(df.source == 'google_form').sum()} from the form)")
    df = df.dropna(subset=["stress_level", "focus_score", "procrastination"])
    df = df[df.stress_level.between(1, 10)]
    if len(df) < MIN_ROWS:
        sys.exit(f"Only {len(df)} usable rows; need at least {MIN_ROWS}.")

    X = df[["stress_level"]].rename(columns={"stress_level": "stress"}).astype(float)
    # rows the current model has never seen: check-ins made through the app
    new_rows = (df.source == "app").values
    if new_rows.sum() < MIN_NEW:
        sys.exit(f"Only {new_rows.sum()} new app check-ins so far; wait until there are at least {MIN_NEW}.")
    save = "--save" in sys.argv

    for target, fname in [("focus_score", "focus_model.pkl"), ("procrastination", "procrastination_model.pkl")]:
        y = df[target].astype(float).values
        # fair test: both models are scored only on the new app check-ins,
        # which the current model never saw and the new model sees only through cross-validation
        yn = y[new_rows]
        baseline = float(np.abs(yn - y[~new_rows].mean()).mean())
        new_err = float(np.abs(cv_predict(X, y)[new_rows] - yn).mean())
        old = joblib.load(os.path.join(HERE, fname))
        old_err = float(np.abs(old.predict(X[new_rows]) - yn).mean())
        print(f"\n{target} (on {new_rows.sum()} new check-ins): guess-average {baseline:.3f} | current model {old_err:.3f} | new model {new_err:.3f}")

        if new_err < old_err and new_err < baseline:
            final = new_model().fit(X, y)
            print(f"  -> new model is better. Coefficient for stress: {final[-1].coef_[0]:+.3f}")
            if save:
                joblib.dump(final, os.path.join(HERE, fname))
                print(f"  -> saved {fname}")
        else:
            print("  -> keeping the current model")

    if save:
        print(f"\nDone. Update MODEL_VERSION in app.py (e.g. 'v6-{len(df)}-rows'), commit the .pkl files and push.")


if __name__ == "__main__":
    main()
