"""Other point models, to ask whether a better model makes the scanner problem go away,
and conformalized quantile regression (CQR) as the standard alternative route to
age-adaptive intervals."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.svm import SVR

from .model import _log1p_clip, make_model


def make(name):
    if name == "ridge":
        return make_model()
    if name == "gradient boosting":
        return make_pipeline(FunctionTransformer(_log1p_clip),
                             HistGradientBoostingRegressor(max_iter=150, learning_rate=0.1,
                                                           max_leaf_nodes=15, l2_regularization=1.0,
                                                           random_state=0))
    if name == "kernel SVR":
        return make_pipeline(FunctionTransformer(_log1p_clip), StandardScaler(),
                             SVR(C=3.0, epsilon=0.05, gamma="scale"))
    if name == "ridge + boosting average":
        return _Avg([make("ridge"), make("gradient boosting")])
    raise ValueError(name)


def make_quantile(q):
    return make_pipeline(FunctionTransformer(_log1p_clip),
                         HistGradientBoostingRegressor(loss="quantile", quantile=q, max_iter=300,
                                                       learning_rate=0.05, max_leaf_nodes=15,
                                                       l2_regularization=1.0, random_state=0))


class _Avg:
    def __init__(self, models):
        self.models = models

    def fit(self, X, y):
        for m in self.models:
            m.fit(X, y)
        return self

    def predict(self, X):
        return np.mean([m.predict(X) for m in self.models], axis=0)
