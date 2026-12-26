\# Zippto Night Owl – Dashboard Documentation



\## 1. Dashboard Overview



The Zippto Night Owl dashboard is an interactive Streamlit application designed to monitor business performance, late-night profitability, order quality, and free-delivery experiment results.



The dashboard uses cleaned analytical data stored in DuckDB and provides interactive filters, visualizations, order-level details, and CSV export functionality.



\## 2. Technology Stack



\- Python – Data processing and application logic

\- Streamlit – Interactive dashboard interface

\- DuckDB – Analytical database

\- Pandas – Data manipulation and aggregation

\- Plotly – Interactive charts



\## 3. Dashboard Filters



The dashboard provides the following sidebar filters:



1\. \*\*City:\*\* Multiselect filter for selecting cities.

2\. \*\*Date Range:\*\* Select the analysis period.

3\. \*\*Hour Band:\*\* Multiselect filter for selecting hour bands.

4\. \*\*Experiment Group:\*\* Multiselect filter for selecting experiment groups.



These filters allow users to explore different segments of the available order data.



\## 4. Dashboard Sections



\### 4.1 Business Overview



Displays the main business performance indicators:



\- Delivered Orders

\- Total GMV

\- Net Revenue

\- Average Order Value

\- Total Contribution

\- Night Store Cost

\- Cancellation Rate

\- Refund GMV Rate



These KPIs provide a high-level view of business performance for the selected data.



\### 4.2 Day vs Night Performance



Compares daytime and nighttime operations through:



\- Delivered order volume by time band.

\- Contribution by time band.

\- Interactive Plotly bar charts.

\- Zero-contribution reference line for profitability comparison.



This section helps identify differences in order volume and contribution between day and night operations.



\### 4.3 City-wise Night Profitability



Evaluates late-night business performance across cities.



The section displays:



\- Night orders by city.

\- Night contribution by city.

\- City-level net revenue.

\- Variable contribution.

\- Allocated store cost.

\- Contribution per order.



The dashboard calculates allocated store cost using four night-enabled stores per city:



\*\*City Store Cost = 4 × ₹2,300 × Selected Nights\*\*



This allocation is applied to each city in the selected date range.



\### 4.4 Quality \& Cancellation Analysis



Displays order-quality indicators grouped by time band:



\- Total orders.

\- Cancelled orders.

\- Refund amount.

\- Cancelled-order comparison chart.



This section helps compare cancellation and refund patterns between day and night operations.



\### 4.5 Free Delivery Experiment



Compares experiment groups using night-order data.



The section displays:



\- Experiment group.

\- Night orders.

\- GMV.

\- Net revenue.

\- Variable contribution per order.

\- Night orders by experiment group.



The contribution-per-order calculation in this section is:



\*\*Variable Contribution per Order = (Net Revenue − Night Orders × ₹65) ÷ Night Orders\*\*



The ₹65 variable cost consists of ₹58 rider cost and ₹7 packaging cost.



This metric excludes fixed night store operating costs.



\### 4.6 Order-level Drilldown



Provides detailed order-level records for the selected filters.



Displayed fields include:



\- Order ID

\- Customer ID

\- City

\- Order timestamp

\- Time band

\- Order status

\- GMV

\- Discount

\- Delivery fee

\- Net revenue

\- Refund amount

\- Experiment group



Records are sorted by order timestamp in descending order.



Users can also download the filtered order records as a CSV file using the dashboard's download button.



\## 5. Interactive Features



\- Dynamic filtering using the sidebar.

\- Interactive Plotly charts.

\- City-level profitability comparison.

\- Order-level data exploration.

\- Filtered CSV export.

\- KPI updates based on the selected data.



\## 6. Business Use Cases



The dashboard supports business users in answering questions such as:



1\. How do day and night order volumes compare?

2\. Which cities generate the strongest night contribution?

3\. What is the impact of night store operating costs?

4\. How do cancellation and refund patterns vary by time band?

5\. How does the free-delivery experiment affect night-order volume?

6\. Which individual orders are included in the selected analysis?



\## 7. Methodology and Important Considerations



\- The dashboard uses delivered orders for most revenue and contribution calculations.

\- Cancellation analysis also uses the filtered order dataset, including cancelled orders.

\- Average Order Value is calculated using total GMV divided by delivered orders.

\- City-level night store costs assume four enabled stores per city.

\- The experiment contribution-per-order metric represents variable contribution before fixed store costs.

\- Dashboard values depend on the selected city, date, hour-band, and experiment-group filters.

\- The dashboard is intended for analytical decision support; financial results should be interpreted alongside the documented cost assumptions.



\## 8. Conclusion



The Zippto Night Owl dashboard brings together business KPIs, day-versus-night comparisons, city-level profitability, order-quality analysis, experiment performance, and order-level drilldown in one interactive application.



It enables business stakeholders to explore performance at different levels and evaluate the financial implications of late-night operations.

