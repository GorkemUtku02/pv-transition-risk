import lightgbm as lgb
import pandas as pd

DEFAULT = dict(n_estimators=2000, learning_rate=0.03, num_leaves=31, subsample=0.8, subsample_freq=1,
               colsample_bytree=0.8, random_state=0, verbose=-1)


def _fit(model, X, y, train, val):
    a, b = train & y.notna(), val & y.notna()
    if not a.any() or not b.any():
        raise ValueError("empty training or validation set")
    model.fit(X[a], y[a], eval_set=[(X[b], y[b])], callbacks=[lgb.early_stopping(100, verbose=False)])
    return model


def fit_predict_regressor(X, y, train, val, test, **params):
    m = _fit(lgb.LGBMRegressor(**{**DEFAULT, **params}), X, y, train, val)
    return pd.Series(m.predict(X[test]), index=X.index[test])


def fit_predict_proba(X, y, train, val, test, also_val=False, **params):
    """Probability of class 1 on the labelled test rows. With also_val=True, returns (val, test) so that a
    decision threshold can be chosen on validation predictions without touching the test split."""
    m = _fit(lgb.LGBMClassifier(**{**DEFAULT, **params}), X, y, train, val)
    pred = lambda mask: pd.Series(m.predict_proba(X[mask & y.notna()])[:, 1], index=X.index[mask & y.notna()])
    return (pred(val), pred(test)) if also_val else pred(test)
