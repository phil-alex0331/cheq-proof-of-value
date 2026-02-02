from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

import pandas as pd

# -----------------------
# Configuration
# -----------------------

CSV_PATH = "sample-traffic-data.csv"
OUTPUT_JSON = "processed_sessions.json"

BLOCKLISTED_COUNTRIES = {"China", "Russia"}
BOT_UA_PATTERN = r"bot|crawl|spider|scraper|curl|python|wget"

# Risk weights (sum capped at 100)
WEIGHTS = {
    "impossible": 40,
    "bot_ua": 40,
    "velocity": 30,
    "geo": 30,
}

# -----------------------
# Load Data
# -----------------------

def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df

# -----------------------
# Detection Rules
# -----------------------

def detect_impossible_behavior(df: pd.DataFrame) -> pd.Series:
    return (df["time_on_page"] == 0) & (df["form_submitted"])


def detect_bot_user_agent(df: pd.DataFrame) -> pd.Series:
    empty_ua = df["user_agent"].isna() | (df["user_agent"].str.strip() == "")
    bot_keywords = df["user_agent"].str.contains(
        BOT_UA_PATTERN, case=False, na=False
    )
    return empty_ua | bot_keywords


def detect_geo_blocklist(df: pd.DataFrame) -> pd.Series:
    return df["country"].isin(BLOCKLISTED_COUNTRIES)


def detect_velocity(df: pd.DataFrame) -> pd.Series:
    # Work on a sorted copy and preserve original row index
    df_sorted = (
        df
        .reset_index()   # preserves original row index
        .sort_values(["ip_address", "timestamp"])
    )

    df_sorted["flag_velocity"] = False

    for ip, group in df_sorted.groupby("ip_address"):
        # Use timestamp as index ONLY for rolling calculation
        rolling_counts = (
            group
            .set_index("timestamp")
            .index
            .to_series()
            .rolling("60s")
            .count()
        )

        df_sorted.loc[group.index, "flag_velocity"] = rolling_counts.gt(10).to_numpy()

    # Restore original row order
    return (
        df_sorted
        .set_index("index")["flag_velocity"]
        .reindex(df.index, fill_value=False)
    )




# -----------------------
# Scoring + Verdict
# -----------------------

def apply_detection(df: pd.DataFrame) -> pd.DataFrame:
    df["flag_impossible"] = detect_impossible_behavior(df)
    df["flag_bot_ua"] = detect_bot_user_agent(df)
    df["flag_geo"] = detect_geo_blocklist(df)
    df["flag_velocity"] = detect_velocity(df)

    df["risk_score"] = (
        df["flag_impossible"].astype(int) * WEIGHTS["impossible"]
        + df["flag_bot_ua"].astype(int) * WEIGHTS["bot_ua"]
        + df["flag_velocity"].astype(int) * WEIGHTS["velocity"]
        + df["flag_geo"].astype(int) * WEIGHTS["geo"]
    ).clip(0, 100)

    df["verdict"] = "Valid"
    df.loc[df["risk_score"] >= 40, "verdict"] = "Suspicious"
    df.loc[df["risk_score"] >= 80, "verdict"] = "Bot"

    return df

# -----------------------
# Output
# -----------------------

def main():
    df = load_data(CSV_PATH)
    df = apply_detection(df)

    df.to_json(OUTPUT_JSON, orient="records", indent=2)

    print("\nDetection Summary")
    print("------------------")
    print("Impossible behavior:", df["flag_impossible"].sum())
    print("Bot user agents:    ", df["flag_bot_ua"].sum())
    print("Geo blocklisted:    ", df["flag_geo"].sum())
    print("High velocity:      ", df["flag_velocity"].sum())
    print("Total suspicious:   ", (df["verdict"] != "Valid").sum())

    print(f"\nSaved output to {OUTPUT_JSON}")
    print("\nSample flagged rows:")
    print(df[df["verdict"] != "Valid"].head())


if __name__ == "__main__":
    main()
