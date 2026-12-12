import numpy as np
import pandas as pd
from sklearn.datasets import make_classification
from .config import SENSOR_COLUMNS

def create_training_data(n_samples: int = 12000, random_state: int = 42) -> pd.DataFrame:
    """Create illustrative labeled sensor history; replace with real historical data."""
    rng = np.random.default_rng(random_state)
    latent, target = make_classification(
        n_samples=n_samples, n_features=6, n_informative=5, n_redundant=0,
        n_clusters_per_class=2, weights=[0.88, 0.12], class_sep=1.0,
        random_state=random_state
    )
    # Map latent dimensions to plausible engineering ranges.
    frame = pd.DataFrame({
        "temperature": 65 + latent[:, 0] * 9,
        "vibration": 2.2 + latent[:, 1] * 0.8,
        "pressure": 85 + latent[:, 2] * 8,
        "rpm": 1500 + latent[:, 3] * 140,
        "current": 12 + latent[:, 4] * 2.5,
        "humidity": 45 + latent[:, 5] * 9,
    })
    # Add modest noise and occasional missing observations to mimic telemetry.
    for col in SENSOR_COLUMNS:
        frame[col] += rng.normal(0, frame[col].std() * 0.04, n_samples)
        missing = rng.random(n_samples) < 0.015
        frame.loc[missing, col] = np.nan
    frame["failure_within_24h"] = target.astype(int)
    return frame
