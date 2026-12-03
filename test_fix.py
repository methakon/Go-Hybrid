
import sys
import os
import pandas as pd

# Add the repo to sys.path
sys.path.insert(0, os.path.join(os.getcwd(), 'bounties/AUREN'))

from engine.metrics import max_drawdown

# Test case: pr = [-0.20, -0.15, 0.05]
# Expected MDD: -0.32
pr = pd.Series([-0.20, -0.15, 0.05])
result = max_drawdown(pr)
print(f"MDD Result: {result}")
if abs(result - (-0.32)) < 1e-7:
    print("FIX VERIFIED IN ENGINE")
else:
    print("FIX FAILED")
