
import pandas as pd
import numpy as np

def max_drawdown_buggy(pr: pd.Series) -> float:
    # BUG: value starts from the first return, missing the initial 1.0 peak.
    value = (1 + pr).cumprod()
    # value = [0.80, 0.68, 0.714]
    # value.cummax() = [0.80, 0.80, 0.80]
    # value / value.cummax() - 1 = [0.0, -0.15, -0.1075]
    # min() = -0.15 (Incorrect!)
    return float((value / value.cummax() - 1).min())

def max_drawdown_fixed(pr: pd.Series) -> float:
    # FIX: Prepend 1.0 to the wealth series
    wealth = pd.concat([pd.Series([1.0]), (1 + pr).cumprod()]).reset_index(drop=True)
    # wealth = [1.00, 0.80, 0.68, 0.714]
    # wealth.cummax() = [1.00, 1.00, 1.00, 1.00]
    # wealth / wealth.cummax() - 1 = [0.0, -0.20, -0.32, -0.286]
    # min() = -0.32 (Correct!)
    return float((wealth / wealth.cummax() - 1).min())

pr = pd.Series([-0.20, -0.15, 0.05])
buggy = max_drawdown_buggy(pr)
fixed = max_drawdown_fixed(pr)

print(f"Buggy: {buggy}")
print(f"Fixed: {fixed}")
if abs(fixed - (-0.32)) < 1e-7:
    print("VERIFIED")
