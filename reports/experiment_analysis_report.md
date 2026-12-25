\# Zippto Night Owl – Experiment Analysis Report



\## 1. Objective



This report evaluates the impact of the free-delivery experiment on late-night customer behaviour and business economics.



The analysis compares the Control group with the Free Delivery treatment group to understand changes in customer conversion, order frequency, average order value, and contribution.



\## 2. Experiment Design



The experiment assignment dataset contains 42,000 users.



| Group | Assigned Users |

|---|---:|

| Control | 20,902 |

| Free Delivery | 21,098 |

| Total | 42,000 |



\- Control: Customers assigned to the control experience.

\- Treatment: Customers assigned to the free-delivery experience.

\- Primary frequency metric: Night orders per assigned user.

\- Conversion metric: Share of assigned users who placed at least one night order.



\## 3. Experiment Performance



| Metric | Control | Free Delivery |

|---|---:|---:|

| Assigned users | 20,902 | 21,098 |

| Night buyers | 4,426 | 4,542 |

| Night orders | 13,589 | 15,754 |

| Conversion rate | 21.175% | 21.528% |

| Orders per assigned user | 0.650 | 0.747 |

| Orders per buyer | 3.070 | 3.469 |

| Average order value | ₹474.54 | ₹475.54 |



\### Key Observations



\- The treatment group generated 15,754 night orders compared with 13,589 in control.

\- Orders per assigned user increased by approximately 14.85%.

\- Conversion increased by approximately 0.353 percentage points.

\- Average order value remained broadly similar between groups.



\## 4. Statistical Significance



\### 4.1 Orders per Assigned User



A Welch two-sample t-test was used to compare customer-level order frequency between the two groups.



| Statistic | Result |

|---|---:|

| Control mean | 0.6501 |

| Treatment mean | 0.7467 |

| Difference | 0.0966 |

| 95% confidence interval | 0.067 to 0.1262 |

| p-value | 1.66 × 10⁻¹⁰ |



\*\*Interpretation:\*\* The treatment group had significantly higher night orders per assigned user. The confidence interval is entirely above zero, supporting a positive treatment effect on order frequency.



\### 4.2 Conversion Rate



A two-proportion z-test was used to compare conversion rates.



| Statistic | Result |

|---|---:|

| Control conversion | 21.175% |

| Treatment conversion | 21.528% |

| Difference | +0.353 percentage points |

| 95% confidence interval | -0.431 to 1.137 percentage points |

| p-value | 0.37728 |



\*\*Interpretation:\*\* The observed conversion

