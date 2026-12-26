# Zippto Night Owl ? AI Judgment Report

## 1. Objective

This report explains how AI assistance was used during the Zippto Night Owl analysis, how AI-generated outputs were verified, and where independent analytical judgment was required.

The objective was to use AI as a productivity and analytical support tool without treating its outputs as automatically correct.

## 2. Where AI Was Used

AI assistance supported the project workflow in the following areas:

1. **SQL assistance:** Structuring, reviewing, and refining SQL queries for business questions.
2. **Python assistance:** Supporting development and debugging of data-cleaning and analysis scripts.
3. **Statistical analysis:** Interpreting experiment metrics, confidence intervals, p-values, and novelty effects.
4. **Business interpretation:** Translating analytical findings into business insights and recommendations.
5. **Documentation:** Organizing analytical reports and the CFO decision memo.
6. **Dashboard development:** Supporting dashboard structure, metric presentation, and documentation.

AI was used as a supporting tool. Data processing, calculations, and business conclusions required verification against the underlying datasets.

## 3. How AI Outputs Were Verified

AI-assisted suggestions and outputs were checked through:

- Comparing raw, intermediate, and cleaned row counts.
- Checking duplicate order IDs and refund IDs.
- Verifying refund-to-original-order matching.
- Reviewing timestamp conversion and IST-based night-hour definitions.
- Executing SQL queries directly against DuckDB.
- Comparing SQL results with previously calculated Python analysis.
- Rechecking financial calculations using documented revenue and cost assumptions.
- Reviewing experiment group sizes and customer-level metrics.
- Checking statistical test results, p-values, and confidence intervals.
- Validating that business recommendations were consistent with calculated results.

Important metrics were not accepted solely because an AI system suggested them.

## 4. Actual Issue Identified During AI-Assisted Review

An important scope error was identified while reviewing the delivered-order metric.

The value **173,726** represents delivered orders since the launch date of 28 September 2026. It does not represent all delivered orders in the complete cleaned dataset.

The complete cleaned dataset contains **316,981 delivered orders**.

The SQL definition and report were corrected to distinguish:

- Complete cleaned-dataset delivered orders: 316,981.
- Post-launch delivered orders: 173,726.

This issue demonstrated that a numerically correct result can still be misleading when its analysis period or metric scope is described incorrectly.

The correction was verified by executing the revised SQL query directly against the DuckDB database.

A separate refund-rate review also demonstrated the importance of defining metrics explicitly. The reproducible refund GMV rates were retained as 1.81% for Day and 2.72% for Night, rather than adopting alternative figures that could not be reproduced from the documented calculation.

## 5. Human Judgment and Limitations

Independent judgment was required when:

- Defining night operations as 00:00?03:59 IST.
- Selecting and reviewing data-cleaning rules.
- Deciding how fixed night store costs should be allocated.
- Distinguishing variable contribution from total contribution.
- Separating order frequency from conversion rate.
- Interpreting statistical significance alongside business impact.
- Deciding whether increased order frequency justified weaker contribution economics.

AI assistance cannot independently establish that business assumptions are correct. The analyst remains responsible for validating assumptions, checking calculations, and understanding their effect on business decisions.

## 6. Responsible Use of AI

AI was used to improve analytical productivity, not to replace data validation or business judgment.

The analysis relies on outputs from cleaned datasets, SQL queries, Python scripts, and statistical tests. Business conclusions are based on verified results and documented assumptions.

AI-generated interpretations were reviewed before inclusion in project deliverables. Where a result could not be reproduced, it was not presented as a verified finding.

## 7. Conclusion

AI assistance helped accelerate SQL development, Python debugging, statistical interpretation, dashboard development, and documentation.

The correction of the delivered-order metric scope demonstrates why AI-assisted analysis requires independent verification. Accurate business reporting depends not only on correct calculations but also on precise definitions, time periods, and transparent assumptions.
