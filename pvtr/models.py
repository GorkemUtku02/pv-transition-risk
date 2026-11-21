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


def fit_predict_proba(X, y, train, val, test, **params):
    m = _fit(lgb.LGBMClassifier(**{**DEFAULT, **params}), X, y, train, val)
    t = test & y.notna()
    return pd.Series(m.predict_proba(X[t])[:, 1], index=X.index[t])
