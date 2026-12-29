"""Extract loans from CSV, clean with Pandas, load into PostgreSQL."""
import os
import pandas as pd
from sqlalchemy import create_engine


def clean_loans(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["loan_id"] = df["loan_id"].str.strip().str.upper()
    df["status"] = df["status"].str.strip().str.lower()
    df = df.dropna(subset=["loan_id", "balance"])   # reject incomplete rows
    return df.drop_duplicates(subset="loan_id").reset_index(drop=True)


if __name__ == "__main__":
    engine = create_engine(os.environ["DATABASE_URL"])
    loans = clean_loans(pd.read_csv("data/loans.csv", dtype={"phone_code": str}))
    loans.to_sql("loans", engine, if_exists="replace", index=False)
    print(f"Loaded {len(loans)} loans")
