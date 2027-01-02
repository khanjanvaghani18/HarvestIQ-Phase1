
from pathlib import Path
import pandas as pd
import logging

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "clean"
PRIVATE_DIR = BASE_DIR / "private"

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
PRIVATE_DIR.mkdir(parents=True, exist_ok=True)

MAPPING_FILE = PRIVATE_DIR / "member_id_mapping.csv"

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

UNIT_CONVERSION = {
    "QTL": 1.0,
    "KG": 0.01,
    "BAG": 0.65
}

REQUIRED_COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "MEMBER_NO",
    "GRADE", "QTY", "UNIT", "RATE", "AMOUNT"
]

PRIVATE_COLUMNS = [
    "PARTY_NAME", "MOBILE", "VILLAGE",
    "MEMBER_NO", "PARTY_CODE", "REMARKS"
]


def load_member_mapping(member_numbers):
    """Load or create a persistent private member-ID mapping."""

    if MAPPING_FILE.exists():
        mapping = pd.read_csv(MAPPING_FILE, dtype=str).fillna("")

        if not {"MEMBER_NO", "FARMER_ID"}.issubset(mapping.columns):
            raise ValueError("Private mapping has an invalid structure.")

        if mapping["MEMBER_NO"].duplicated().any():
            raise ValueError("Duplicate registration numbers in private mapping.")

        if mapping["FARMER_ID"].duplicated().any():
            raise ValueError("Duplicate farmer IDs in private mapping.")

    else:
        mapping = pd.DataFrame(columns=["MEMBER_NO", "FARMER_ID"])

    existing_numbers = set(mapping["MEMBER_NO"])
    new_numbers = sorted(set(member_numbers) - existing_numbers)

    existing_ids = mapping["FARMER_ID"].tolist()
    used_numbers = [
        int(value[1:]) for value in existing_ids
        if value.startswith("F") and value[1:].isdigit()
    ]

    next_id = max(used_numbers, default=0) + 1

    new_rows = []
    for number in new_numbers:
        new_rows.append({
            "MEMBER_NO": number,
            "FARMER_ID": f"F{next_id:03d}"
        })
        next_id += 1

    if new_rows:
        mapping = pd.concat(
            [mapping, pd.DataFrame(new_rows)],
            ignore_index=True
        )

    mapping.to_csv(MAPPING_FILE, index=False)

    return dict(zip(mapping["MEMBER_NO"], mapping["FARMER_ID"]))


def clean_data():

    files = sorted(RAW_DIR.glob("*.csv"))

    if not files:
        raise FileNotFoundError("No raw CSV files found.")

    frames = []

    for file in files:
        df = pd.read_csv(file, dtype=str)
        df.columns = df.columns.str.strip().str.upper()

        missing = set(REQUIRED_COLUMNS) - set(df.columns)
        if missing:
            raise ValueError("A source file is missing required columns.")

        frames.append(df)

    data = pd.concat(frames, ignore_index=True)
    total_records = len(data)

    # Detect exact duplicates using original source values.
    duplicate = data.duplicated(keep="first")

    # Normalise text fields.
    for col in ["TYPE", "GRADE", "UNIT"]:
        data[col] = data[col].fillna("").str.strip()

    # Normalise registration numbers without exposing them.
    data["MEMBER_NO"] = data["MEMBER_NO"].fillna("").str.strip()

    # Generate stable anonymised IDs.
    valid_numbers = data.loc[
        data["MEMBER_NO"] != "", "MEMBER_NO"
    ].unique()

    member_mapping = load_member_mapping(valid_numbers)

    data["FARMER_ID"] = data["MEMBER_NO"].map(member_mapping)
    data["FARMER_ID"] = data["FARMER_ID"].fillna("MISSING_ID")

    # Flag registration numbers associated with multiple names.
    identity_review = set()

    if "PARTY_NAME" in data.columns:
        names = data["PARTY_NAME"].fillna("").str.strip()
        check = pd.DataFrame({
            "member": data["MEMBER_NO"],
            "name": names
        })

        check = check[
            (check["member"] != "") & (check["name"] != "")
        ]

        name_counts = check.groupby("member")["name"].nunique()
        identity_review = set(name_counts[name_counts > 1].index)

    data["IDENTITY_REVIEW_FLAG"] = (
        data["MEMBER_NO"].isin(identity_review)
    )

    # Convert numeric fields safely.
    for col in ["QTY", "RATE", "AMOUNT", "ADVANCE_ADJ"]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    # Standardise all quantities into Qtl.
    data["UNIT"] = data["UNIT"].str.upper()

    unknown_units = ~data["UNIT"].isin(UNIT_CONVERSION)

    if unknown_units.any():
        raise ValueError("Unknown quantity units found. Cleaning stopped.")

    data["QTY"] = data["QTY"] * data["UNIT"].map(UNIT_CONVERSION)
    data["UNIT"] = "Qtl"

    # Identify incomplete records.
    important = ["TXN_DATE", "QTY", "GRADE", "RATE", "AMOUNT"]

    incomplete = data[important].isna().any(axis=1)

    for col in ["TXN_DATE", "GRADE"]:
        incomplete |= data[col].fillna("").astype(str).str.strip().eq("")

    data["RECORD_STATUS"] = "Complete"
    data.loc[incomplete, "RECORD_STATUS"] = "Incomplete"

    # Preserve and flag exact duplicate occurrences.
    data["DUPLICATE_FLAG"] = duplicate

    # Only complete, non-duplicate records enter analytical totals.
    data["INCLUDED_IN_TOTALS"] = (
        (data["RECORD_STATUS"] == "Complete")
        & (~data["DUPLICATE_FLAG"])
    )

        # Remove personal and original identification fields.
    data = data.drop(
        columns=[c for c in PRIVATE_COLUMNS if c in data.columns]
    )
    # Save clean output.
    data.to_csv(CLEAN_DIR / "harvestiq_clean.csv", index=False)

    # Save aggregate quality report only.
    summary = pd.DataFrame({
        "Metric": [
            "Total records",
            "Incomplete records",
            "Exact duplicate occurrences",
            "Records with missing registration numbers",
            "Unique anonymised farmer IDs",
            "Registration numbers flagged for identity review",
            "Records included in analytical totals"
        ],
        "Count": [
            total_records,
            int(incomplete.sum()),
            int(duplicate.sum()),
            int((data["FARMER_ID"] == "MISSING_ID").sum()),
            len(member_mapping),
            len(identity_review),
            int(data["INCLUDED_IN_TOTALS"].sum())
        ]
    })

    summary.to_csv(CLEAN_DIR / "quality_summary.csv", index=False)

    logger.info("Cleaning completed successfully.")
    logger.info("Total records processed: %s", total_records)
    logger.info("Anonymised member mapping updated privately.")
    logger.info("All output quantities standardised to Qtl.")


if __name__ == "__main__":
    clean_data()
