\# HarvestIQ – Decision Log



\## Decision 001: Standard Quantity Unit

\*\*Decision:\*\* All quantities will be converted into Quintal (Qtl).



\*\*Rules:\*\*

\- Qtl = unchanged

\- Kg = quantity / 100

\- Bag = quantity × 65 / 100



\*\*Reason:\*\* Confirmed in the client's BRD.



\## Decision 002: Farmer Identification

\*\*Decision:\*\* Use MEMBER\_NO as the provisional farmer identification key.



\*\*Reason:\*\* The client confirmed that member registration numbers should be used because farmer names are not unique.



\*\*Implementation:\*\* Assign stable anonymised IDs such as F001, F002, etc.



\*\*Privacy:\*\* Original registration numbers and their mapping will remain in a private, Git-ignored file.



\## Decision 003: Identity Inconsistencies

\*\*Observation:\*\* Some registration numbers are associated with multiple recorded names. One registration number is associated with 1,024 transactions and 116 different recorded names.



\*\*Decision:\*\* Retain these records and flag them for identity review. Do not merge or delete identities based on names.



\*\*Pending confirmation:\*\* Validate unusual registration-number formats against the original member registration records.



\## Decision 004: Missing Registration Numbers

\*\*Decision:\*\* Records without MEMBER\_NO will receive the status MISSING\_ID.



\*\*Reason:\*\* Farmer identities must not be guessed from names, phone numbers or addresses.



\## Decision 005: Duplicate Records

\*\*Decision:\*\* Flag exact duplicate occurrences and exclude them from analytical totals until reviewed.



\## Decision 006: Incomplete Records

\*\*Decision:\*\* Preserve incomplete records, flag them and exclude them from analytical totals. Report them separately.



\## Decision 007: Data Privacy

\*\*Decision:\*\* Farmer names, mobile numbers, village/address details and original registration numbers must not appear in public clean datasets, logs or repository files.

