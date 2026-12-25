
import pandas as pd
from scipy.stats import chi2_contingency

# Load data
assignment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

customers = pd.read_csv(
    "data/raw/customers.csv"
)

# Join customer city with experiment groups
df = assignment.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left"
)

print("CUSTOMER CITY DISTRIBUTION")
print(
    pd.crosstab(
        df["city"],
        df["experiment_group"]
    )
)

# Chi-square test
table = pd.crosstab(
    df["city"],
    df["experiment_group"]
)

chi2, p_value, dof, expected = chi2_contingency(table)

print("\nRANDOMIZATION BALANCE TEST")
print("Chi-square:", round(chi2, 4))
print("Degrees of freedom:", dof)
print("P-value:", round(p_value, 4))

if p_value >= 0.05:
    print("Result: No significant city imbalance detected.")
else:
    print("Result: Significant city imbalance detected.")
