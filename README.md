[🌐 **Live Dashboard – Zippto Night Owl**](https://zippto-night-owl-demo.streamlit.app/)

# \# 🌙 Zippto Night Owl – Late-Night Business Analytics

# 

# \*\*A Data Analytics and GenAI-assisted business intelligence project evaluating the performance, profitability, and customer behaviour of late-night quick-commerce operations.\*\*

# 

# \## 📌 Project Overview

# 

# Zippto Night Owl analyses whether late-night quick-commerce operations can generate sustainable business value.

# 

# The project examines order performance, city-level profitability, cancellations, refunds, and a free-delivery experiment to support data-driven business decisions.

# 

# The analysis focuses on the period starting \*\*28 September 2026\*\*.

# 

# \## 🎯 Business Objectives

# 

# \- Evaluate day versus night business performance.

# \- Calculate night operations' unit economics.

# \- Identify city-level profitability differences.

# \- Analyse order cancellations and refunds.

# \- Evaluate the impact of free delivery on customer behaviour.

# \- Measure experiment outcomes using statistical methods.

# \- Present findings through an interactive dashboard and CFO memo.

# 

# \## 🛠️ Technology Stack

# 

# | Category | Technologies |

# |---|---|

# | Programming | Python |

# | Database | DuckDB |

# | Data Analysis | Pandas, NumPy |

# | Visualization | Streamlit, Plotly |

# | Statistical Analysis | SciPy, Statsmodels |

# | Query Language | SQL |

# | Development | VS Code, Git, GitHub |

# 

# \## 📊 Dashboard Features

# 

# The Streamlit dashboard includes:

# 

# 1\. \*\*Business Overview\*\* – Delivered orders, GMV, net revenue, AOV, contribution, store cost, cancellation rate, and refund rate.

# 2\. \*\*Day vs Night Performance\*\* – Comparison of order volume and contribution.

# 3\. \*\*City-wise Night Profitability\*\* – City-level night contribution and contribution per order.

# 4\. \*\*Quality \& Cancellation Analysis\*\* – Cancellation and refund indicators.

# 5\. \*\*Free Delivery Experiment\*\* – Experiment-group performance and contribution.

# 6. **Privacy-safe Aggregates** – City, hour-band, week and experiment-group filters; no order-level drilldown or customer/transaction exports.

# 

# \### Interactive Filters

# 

# \- City

# \- Week

# \- Hour band

# \- Experiment group

# 

# \## 📈 Key Business Findings

# 

# \### Day vs Night Performance

# 

# | Metric | Day | Night |

# |---|---:|---:|

# | Delivered Orders | 144,383 | 29,343 |

# | AOV | ₹575.30 | ₹475.08 |

# | On-time Delivery | 66.58% | 80.31% |

# | Cancellation Rate | 2.49% | 4.10% |

# | Refund GMV Rate | 1.81% | 2.72% |

# 

# \### Night Unit Economics

# 

# \- Night variable contribution: ₹1,429,286.57

# \- Allocated night store cost: ₹2,060,800

# \- Total night contribution: \*\*-₹631,513.43\*\*

# \- Contribution per night order: \*\*-₹21.52\*\*

# 

# \### Free Delivery Experiment

# 

# \- Orders per assigned user increased by approximately 14.85%.

# \- Conversion-rate difference was not statistically significant.

# \- Control contribution per order: ₹61.99.

# \- Free-delivery contribution per order: ₹37.26.

# \- The treatment effect weakened after the first 28 days.

# 

# \## 🧪 SQL Business Analysis

# 

# The project includes 12 SQL business questions covering:

# 

# 1\. Total delivered orders.

# 2\. Net GMV by city.

# 3\. Night-order share.

# 4\. Day versus night AOV.

# 5\. On-time delivery percentage.

# 6\. Cancellation rate.

# 7\. Repeat night customer rate.

# 8\. Refund rate.

# 9\. Night orders by city.

# 10\. Night contribution margin by city.

# 11\. Free-delivery experiment frequency.

# 12\. Contribution economics by experiment group.

# 

# All 12 SQL queries were executed successfully against the analytical database during validation.

# 

# SQL file: `sql/business\_questions.sql`

# 

# \## 📁 Project Structure

# 

# ```text

# zippto-night-owl/

# │

# ├── app.py

# ├── README.md

# ├── requirements.txt

# ├── .gitignore

# │

# ├── .streamlit/

# │   └── config.toml

# │

# ├── data/

# │   ├── raw/

# │   └── processed/

# │

# ├── reports/

# │   ├── sql\_business\_analysis.md

# │   ├── data\_quality\_report.md

# │   ├── unit\_economics\_report.md

# │   ├── experiment\_analysis\_report.md

# │   ├── dashboard\_documentation.md

# │   ├── cfo\_memo.md

# │   └── ai\_judgment.md

# │

# ├── sql/

# │   └── business\_questions.sql

# │

# └── src/

# &#x20;   ├── clean\_data.py

# &#x20;   ├── create\_database.py

# &#x20;   ├── create\_public\_database.py

# &#x20;   ├── experiment\_analysis.py

# &#x20;   ├── experiment\_economics.py

# &#x20;   └── other analysis and validation scripts

# ```

# 

# \## ⚙️ Local Setup

# 

# \### 1. Clone the repository

# 

# ```bash

# git clone https://github.com/lokesh2525/zippto-night-owl1.git

# cd zippto-night-owl1

# ```

# 

# \### 2. Create a virtual environment

# 

# ```bash

# python -m venv venv

# ```

# 

# Activate it on Windows:

# 

# ```powershell

# .\\venv\\Scripts\\Activate.ps1

# ```

# 

# \### 3. Install dependencies

# 

# ```bash

# pip install -r requirements.txt

# ```

# 

# \### 4. Prepare the analytical database

# 

# Place the authorized analytical DuckDB database at the path configured in `app.py`.

# 

# The original raw datasets and private analytical database should not be published publicly.

# 

# \### 5. Run the dashboard

# 

# ```bash

# streamlit run app.py

# ```

# 

# \## 📄 Project Reports

# 

# The `reports/` directory contains:

# 

# \- Data Quality Report

# \- Unit Economics Report

# \- SQL Business Analysis

# \- Experiment Analysis Report

# \- Dashboard Documentation

# \- CFO Decision Memo

# \- AI Judgment Report

# 

# \## 🤖 AI-Assisted Workflow

# 

# AI tools were used to support SQL development, Python debugging, statistical interpretation, and documentation.

# 

# Analytical outputs were checked against the underlying DuckDB data, SQL results, and Python calculations. AI-generated interpretations were not treated as automatically correct.

# 

# \## 💡 Business Conclusion

# 

# Night operations demonstrate customer demand and positive contribution before fixed store costs. However, after allocated store operating costs, night operations generate negative contribution.

# 

# The free-delivery experiment increased order frequency but reduced contribution per order.

# 

# The findings indicate that Zippto should focus on improving city-level operating efficiency and contribution economics rather than pursuing order growth alone.

# 

# \## 👨‍💻 Author

# 

# \*\*Lokesh Fegade\*\*

# 

# B.Tech – Artificial Intelligence and Machine Learning

# 

# \- GitHub: \[lokesh2525](https://github.com/lokesh2525)

# \- LinkedIn: \[Lokesh Fegade](https://www.linkedin.com/in/lokeshfegade25/)

# 

# \---

# 

# \*Zippto Night Owl – Data-driven decisions for sustainable late-night operations.\*
