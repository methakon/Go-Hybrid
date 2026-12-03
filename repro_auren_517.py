
import pandas as pd

def max_drawdown(pr: pd.Series) -> float:
    # This is the (buggy) implementation described in the issue
    value = (1 + pr).cumprod()
    return float((value / value.cummax() - 1).min())

def max_drawdown_fixed(pr: pd.Series) -> float:
    # Prepending 1.0 to include initial capital in the wealth curve
    value = pd.concat([pd.Series([1.0]), (1 + pr).cumprod()])
    return float((value / value.cummax() - 1).min())

# Test case from issue: pr = [-0.20, -0.15, 0.05]
# Wealth path: 1.00 -> 0.80 -> 0.68 -> 0.714
# Expected MDD: (0.68 / 1.00) - 1 = -0.32
pr = pd.Series([-0.20, -0.15, 0.05])
buggy_val = max_drawdown(pr)
fixed_val = max_drawdown_fixed(pr)

print(f"Buggy MDD: {buggy_val}")
print(f"Fixed MDD: {fixed_val}")
print(f"Expected: -0.32")

if abs(fixed_val - (-0.32)) < 1e-9:
    print("FIX VERIFIED")
