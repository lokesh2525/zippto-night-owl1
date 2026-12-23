# Zippto Night Owl ? Data Quality Report

## 1. Objective

This report documents the data-quality checks, issues identified, cleaning rules, and before-and-after record counts for the Zippto Night Owl analysis.

## 2. Source Dataset Overview

The project uses orders, customers, stores, riders, experiment assignment, rider cost, and refunds datasets.

- Raw orders: 340,249 rows
- Raw refund records: 10,128 rows
- App source records: 238,025
- Legacy POS source records: 102,224

## 3. Data Quality Issues Identified

| Issue | Records affected | Cleaning approach |
|---|---:|---|
| Exact duplicate order rows | 1,133 | Identified as overlapping duplicate records; not added separately to duplicate-ID removals |
| Duplicate order IDs across raw records | 3,702 extra rows | Deduplicated by order ID within the relevant order/refund pipelines |
| Duplicate order IDs in non-refund order pipeline | 3,579 extra rows | Retained one record per order ID |
| Duplicate refund IDs | 123 extra rows | Retained one refund record per refund ID |
| Raw test-order rows | 917 | Test orders excluded after order deduplication |
| Test orders removed after deduplication | 900 | Excluded from clean orders |
| Missing delivered minutes | 18,921 | Retained as missing; no delivery durations were fabricated |
| Missing delivered minutes among delivered rows | 0 | No missing delivery duration in delivered records |
| Unmapped city values after normalization | 0 | All observed city values mapped successfully |
| Unmatched refund records | 0 | Refunds matched to original orders |

**Duplicate-count interpretation:** The 1,133 exact duplicate rows overlap with duplicate order-ID records. They must not be added to the 3,702 duplicate-ID extra rows. The 3,702 raw duplicate-ID extras comprise 3,579 extra rows in the non-refund order pipeline and 123 duplicate refund IDs.

## 4. Cleaning Rules Applied

1. Standardized city names using a predefined mapping:
   - Bangalore and BLR ? Bengaluru
   - Bombay and lowercase Mumbai ? Mumbai
   - Gurgaon ? Gurugram
   - Hyd ? Hyderabad
2. Converted `legacy_pos` timestamps from UTC to Asia/Kolkata.
3. Kept app timestamps as IST.
4. Separated `REFUNDED` records from non-refund orders.
5. Deduplicated refunds by refund order ID, retaining the first record.
6. Derived the original order ID by removing the `-R` suffix from refund IDs.
7. Deduplicated non-refund orders by order ID, retaining the first record.
8. Excluded test orders using the `is_test` field.
9. Linked refunds to original orders using the original order ID.
10. Retained missing delivery-duration values rather than estimating them.

## 5. Before-and-After Record Counts

### Order cleaning stages

| Stage | Rows |
|---|---:|
| Raw orders file | 340,249 |
| After separating REFUNDED rows | 330,121 |
| After order-ID deduplication | 326,542 |
| After test-order exclusion | 325,642 |
| **Final clean orders** | **325,642** |

### Final clean orders breakdown

| Status | Rows |
|---|---:|
| Delivered | 316,981 |
| Cancelled | 8,661 |
| **Total** | **325,642** |

### Refund cleaning stages

| Stage | Rows |
|---|---:|
| Raw refund records | 10,128 |
| Duplicate refund records removed | 123 |
| **Final clean refunds** | **10,005** |

## 6. City Normalization

All observed raw city labels were successfully mapped. No unmapped city values remained.

| Normalized city | Rows |
|---|---:|
| Bengaluru | 115,003 |
| Mumbai | 104,103 |
| Gurugram | 60,956 |
| Hyderabad | 60,187 |
| **Total** | **340,249** |

These counts represent normalized raw rows, before separating refunds and excluding test orders.

## 7. Refund Validation

- Raw refund records: 10,128
- Unique refund IDs after deduplication: 10,005
- Duplicate refund records removed: 123
- Unique original order IDs in cleaned refunds: 10,005
- Unmatched refund records: 0
- Absolute refund GMV: ?33,74,553.45

All retained refund records were matched to original orders.

## 8. Timestamp and Analysis Period

- Launch date: 28 September 2026
- Night period: 00:00?03:59 IST
- Day period: 04:00?23:59 IST
- Legacy POS records requiring UTC-to-IST conversion: 102,224
- App records: 238,025
- Cleaned timestamp range: 3 August 2026 to 22 November 2026

Timezone normalization is essential because the day/night analysis depends on the local Indian hour.

## 9. Data Quality Conclusion and Limitations

The cleaning pipeline produces 325,642 clean order records and 10,005 clean refund records. Duplicate records are removed, test orders are excluded, city labels are normalized, and legacy POS timestamps are converted to IST.

Missing delivery-duration values are retained rather than fabricated. Although 18,921 records have missing delivered-minute values in the raw file, none of the delivered records have missing delivery durations.

The duplicate counts describe overlapping checks at different pipeline stages and must not be summed as independent removals. The report reflects the implemented cleaning script and observed database counts.
