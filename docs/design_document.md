# HarvestIQ Phase 1 – Design Document

## 1. Quantity Standardization

**Standard Quantity Unit: Quintal (Qtl)**

According to the Business Requirements Document (BRD LV/DEL/BRD/2026-253), all quantity values in the cleaned dataset must be standardized to Quintal (Qtl).

### 1.1 Original Units Found in Monthly Files

After inspecting all 12 monthly transaction files, the following units were identified:

| Original Unit | Number of Rows | Standard Unit |
|---|---:|---|
| Qtl | 2,193 | Qtl |
| Kg | 687 | Qtl |
| Bag | 698 | Qtl |
| Total | 3,578 | Qtl |

### 1.2 Quantity Conversion Rules

| Original Unit | Conversion Formula | Standard Unit |
|---|---|---|
| Qtl | Quantity remains unchanged | Qtl |
| Kg | Quantity / 100 | Qtl |
| Bag | Quantity * 65 / 100 | Qtl |

One bag is equal to 65 kg, as specified in the BRD.

All converted quantities will use the column name `QTY` and the unit column will contain `Qtl`.

