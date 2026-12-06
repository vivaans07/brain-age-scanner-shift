"""Brain age point model: ridge regression on log-transformed FreeSurfer
features, predicting log(age). Simple, fast on a CPU, and strong on this data."""
import numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.decomposition import PCA
from sklearn.preprocessing import FunctionTransformer, StandardScaler


def _log1p_clip(X):
    return np.log1p(np.clip(X, 0, None))


def make_model():
    return make_pipeline(FunctionTransformer(_log1p_clip), StandardScaler(),
                         RidgeCV(alphas=np.logspace(-2, 4, 30)))


class BrainAgeModel:
    def fit(self, X, age):
        self.m = make_model().fit(X, np.log(age))
        return self

    def predict_log(self, X):
        return self.m.predict(X)

    def predict(self, X):
        return np.exp(self.predict_log(X))

    def fit_embedding(self, X, n_components=10):
        """Low-dimensional scan embedding (PCA of the standardised log features),
        playing the role a CNN's penultimate layer would play for images."""
        self.emb = make_pipeline(FunctionTransformer(_log1p_clip), StandardScaler(),
                                 PCA(n_components, random_state=0)).fit(X)
        return self

    def embed(self, X):
        return self.emb.transform(X)
