# HarvestIQ Phase 1 – Design Document

## 1. Standard Quantity Unit and Conversion Rules

### Standard Unit

The client-approved standard unit for quantity is **Quintal (Qtl)**.

### Units Found in Monthly Files

The monthly transaction files contain the following quantity units:

| Unit | Number of Records | Conversion to Qtl |
|---|---:|---|
| Qtl | 2,193 | No conversion required |
| Kg | 687 | Divide quantity by 100 |
| Bag | 698 | Multiply quantity by 0.65 |

### Conversion Rules

1. Qtl remains unchanged.
2. Kg is converted into Qtl using: Quantity ÷ 100.
3. Bag is converted into Qtl using: Quantity × 0.65, based on the client's rule that one bag equals 65 kg.
4. All quantities in the cleaned dataset are stored using the unit name `Qtl`.

### Farmer Identifier Anonymisation

Farmer identifiers are replaced with generated codes such as F001, F002 and F003. Original registration identifiers are maintained only in a private mapping file, excluded from Git version control.

Records without a reliable registration identifier are marked `MISSING_ID` rather than assigning an unverified farmer identity.

Farmer names, mobile numbers, village/address details and original identifiers are excluded from the cleaned analytical output and logs.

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

## 2. Farmer Identification and Data Privacy

### 2.1 Approved Identification Method

As confirmed by the client, the member registration number (`MEMBER_NO`) will be used as the primary farmer identification field. Farmer names will not be used because names are not unique.

### 2.2 Anonymisation

Original registration numbers will be replaced with anonymised identifiers such as F001, F002 and F003 in clean analytical outputs.

The mapping between registration numbers and anonymised IDs will be maintained separately in a private file that is excluded from version control.

### 2.3 Missing Identifiers

Records with missing registration numbers will be flagged for investigation. No farmer identity will be guessed or generated using names or phone numbers.

### 2.4 Data Privacy

Farmer names, mobile numbers, addresses and original registration numbers must not appear in public clean datasets, logs, reports or repository files.

## 3. Record Quality and Validation

- All source records will be preserved for traceability.
- Incomplete records will be flagged and reported separately.
- Duplicate records will be flagged and excluded from analytical totals until reviewed.
- Cancelled records will be identified and handled separately.
- Only eligible, validated records will be included in analytical calculations.

## 4. Reporting Requirements

The project will generate:
- Monthly procurement comparisons.
- Full-year summary.
- APMC market price comparisons.
- Grade-wise price comparisons.
- Price difference, commission and deduction analysis.
- Separate lists of incomplete, duplicate and cancelled records.

The final board report will be provided in Excel format.