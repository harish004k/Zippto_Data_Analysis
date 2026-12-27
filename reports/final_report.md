# Zippto Night Owl Analytics
## Final Business Analysis Report

### 1. Executive Summary

This project evaluates the business performance and profitability of Zippto's night-time delivery operations.

Night operations are defined as orders placed between 12:00 AM and 3:59 AM IST.

The analysis covers 28 September 2026 to 22 November 2026.

The objective is to understand night demand, customer behaviour, delivery performance, refunds, unit economics, and profitability.

**Key findings:**
- Night orders account for 16.89% of delivered orders since launch.
- Night on-time delivery is better than daytime performance.
- Night customers demonstrate an 85.72% repeat customer rate.
- Night operations generate positive contribution before fixed store costs.
- After fixed store costs, night operations record a loss of ₹6,31,513.43.

### 2. Data Overview

- Total cleaned delivered orders: 316,981
- Delivered orders since launch: 173,726
- Night orders since launch: 29,343
- Day orders since launch: 144,383
- Night order share: 16.89%
- Duplicate records removed: 3,702
- Analysis period: 28 September 2026 to 22 November 2026

### 3. City-wise Business Performance

| City | Net GMV |
|---|---:|
| Bengaluru | ₹32,091,202.91 |
| Mumbai | ₹29,137,953.11 |
| Gurugram | ₹16,988,364.42 |
| Hyderabad | ₹16,775,099.24 |

Bengaluru and Mumbai generated the highest net GMV among the four cities.

### 4. Day vs Night Performance

| Metric | Day | Night |
|---|---:|---:|
| Orders | 144,383 | 29,343 |
| Average Order Value | ₹575.30 | ₹475.08 |
| On-time Delivery | 66.58% | 80.31% |
| Contribution per Order | ₹97.17 | -₹21.52 |
| Refund Rate | 2.99% | 4.62% |

Night operations achieved better on-time delivery performance but had lower average order value and negative contribution per order after fixed night store costs.

### 5. Night Unit Economics

The unit economics calculation uses the following assumptions:

- Gross margin: 22%
- Packaging cost: ₹7 per order
- Rider cost for 12 AM–3:59 AM: ₹58 per order
- Night store cost: ₹2,300 per enabled store per night
- Enabled night stores: 16
- Analysis duration: 56 nights

| Metric | Night Operations |
|---|---:|
| Night Orders | 29,343 |
| Net Revenue | ₹3,336,581.57 |
| Rider Cost | ₹1,701,894.00 |
| Packaging Cost | ₹205,401.00 |
| Contribution Before Store Costs | ₹1,429,286.57 |
| Fixed Store Costs | ₹2,060,800.00 |
| Contribution After Store Costs | -₹631,513.43 |
| Contribution Per Order After Store Costs | -₹21.52 |

Night operations generate positive contribution before fixed store costs. However, fixed store costs exceed this contribution, resulting in an overall operating loss under the stated assumptions.

### 6. City-wise Night Contribution

The following figures represent contribution before fixed store costs.

| City | Night Orders | Contribution per Order |
|---|---:|---:|
| Hyderabad | 5,061 | ₹49.65 |
| Bengaluru | 10,070 | ₹49.39 |
| Mumbai | 8,973 | ₹48.01 |
| Gurugram | 5,239 | ₹47.68 |

All four cities generate positive contribution before fixed store costs.

Hyderabad has the highest contribution per order before fixed costs, while Gurugram has the lowest.

City-level profitability after fixed costs requires a separate allocation of store costs using actual store-level cost and order data.

### 7. Customer Behaviour

- Night repeat customer rate: 85.72%

The high repeat customer rate indicates strong returning customer activity among night customers.

Customer retention should be maintained while improving night order economics.

### 8. Refund Analysis

| Metric | Day | Night |
|---|---:|---:|
| Refund Rate | 2.99% | 4.62% |
| Refund Amount | ₹1,503,782.75 | ₹378,998.28 |

The night refund rate is higher than the daytime refund rate.

The business should investigate night refund reasons, including delivery issues, missing items, cancellations, and order quality.

### 9. Free-Delivery Experiment

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned Users | 20,902 | 21,098 |
| Night Orders | 13,589 | 15,754 |
| Orders per User | 0.6501 | 0.7467 |

**Observed order lift: 14.85%**

The free-delivery group recorded higher observed order frequency than the control group.

However, increased order frequency does not automatically mean higher profitability. Statistical significance, incremental delivery costs, and contribution impact should be evaluated before scaling the campaign.

### 10. Forecasting

A 7-day moving average model was evaluated using historical night orders.

| Metric | Result |
|---|---:|
| MAE | 17.35 |
| RMSE | 25.89 |
| MAPE | 3.52% |

Historical forecast for 23–29 November 2026:

| Date | Forecast Orders |
|---|---:|
| 23 Nov | 505 |
| 24 Nov | 506 |
| 25 Nov | 505 |
| 26 Nov | 498 |
| 27 Nov | 506 |
| 28 Nov | 504 |
| 29 Nov | 504 |
| **Total** | **3,528** |

This is a historical forecast exercise based on the available dataset, not a current forward-looking forecast.

### 11. Key Business Findings

1. Night operations contribute 16.89% of delivered orders since launch.
2. Night on-time delivery performance is stronger than daytime performance.
3. Night average order value is lower than daytime average order value.
4. Night operations generate ₹48.71 contribution per order before fixed store costs.
5. Fixed store costs result in an overall night operating loss of ₹6,31,513.43.
6. All four cities have positive night contribution before fixed store costs.
7. Night refund rate is higher than daytime refund rate.
8. Night repeat customer rate is 85.72%.
9. The free-delivery group recorded 14.85% higher observed orders per user.

### 12. Business Recommendations

1. Review fixed night store operating costs and store utilization.
2. Investigate the profitability of each night-enabled store.
3. Improve night average order value through relevant product bundles and cross-selling.
4. Investigate night refund reasons and reduce avoidable refunds.
5. Maintain strong night on-time delivery performance.
6. Evaluate free-delivery campaign profitability before expanding it.
7. Monitor night contribution per order and fixed store costs regularly.
8. Consider store-level operating changes based on demand and contribution.

### 13. Conclusion

Zippto's night operations demonstrate meaningful customer demand, strong repeat behaviour, and better on-time delivery performance than daytime operations.

However, the analysis identifies a profitability challenge. Night operations generate positive contribution before fixed store costs but become loss-making after accounting for the fixed costs of 16 enabled stores.

The business should focus on improving order value, reducing refunds, optimizing store utilization, and maintaining delivery performance before expanding night operations.

---

**Project:** Zippto Night Owl Analytics  
**Analysis Period:** 28 September 2026 – 22 November 2026  
**Tools:** Python, Pandas, SQL, SQLite, Streamlit, Plotly, Forecasting