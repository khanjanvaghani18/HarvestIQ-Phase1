from pathlib import Path
import pandas as pd
import subprocess
import re

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"

private_values = {
    "names": set(),
    "phone_numbers": set(),
    "addresses": set(),
    "original_identifiers": set()
}

columns = {
    "PARTY_NAME": "names",
    "MOBILE": "phone_numbers",
    "VILLAGE": "addresses",
    "MEMBER_NO": "original_identifiers",
    "PARTY_CODE": "original_identifiers"
}

# Collect values from raw files for comparison only.
for file in RAW_DIR.glob("*.csv"):
    df = pd.read_csv(file, dtype=str)

    for column, category in columns.items():
        if column in df.columns:
            for value in df[column].dropna():
                value = value.strip()
                if len(value) >= 5:
                    private_values[category].add(value.casefold())

# Scan only files tracked by Git.
tracked = subprocess.check_output(
    ["git", "ls-files", "-z"],
    cwd=ROOT
).decode("utf-8").split("\0")

results = {}

for filename in tracked:
    file = ROOT / filename

    if not file.is_file():
        continue

    try:
        content = file.read_text(encoding="utf-8").casefold()
    except (UnicodeDecodeError, OSError):
        continue

    for category, values in private_values.items():
        for value in values:
            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(value)
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, content):
                results.setdefault(filename, set()).add(category)

print("GIT-TRACKED FILE PRIVACY SCAN COMPLETED")

if results:
    print("Potential matches requiring review:")
    for filename, categories in results.items():
        print(filename, ":", ", ".join(sorted(categories)))
else:
    print("No exact personal-data matches found in tracked files.")