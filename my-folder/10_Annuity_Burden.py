import numpy as np
import pandas as pd


def safe_divide(
    numerator: pd.Series,
    denominator: pd.Series,
) -> pd.Series:
    result = numerator.div(
        denominator.replace(0, np.nan)
    )

    return result.replace(
        [np.inf, -np.inf],
        np.nan,
    )