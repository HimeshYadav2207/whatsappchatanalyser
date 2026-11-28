"""Parse common Android and iOS WhatsApp text exports (day-first dates)."""
import re
import pandas as pd

HEADER = re.compile(r"^\s*(?:\[(?P<ios>\d{1,2}[./-]\d{1,2}[./-]\d{2,4},?\s+\d{1,2}:\d{2}(?::\d{2})?\s*(?:[AP]M)?)\]\s*|(?P<android>\d{1,2}[./-]\d{1,2}[./-]\d{2,4},?\s+\d{1,2}:\d{2}(?::\d{2})?\s*(?:[AP]M)?)\s+-\s+)(?P<body>.*)$", re.I)

def chat(data):
    records = []
    for line in data.splitlines():
        line = line.replace("\u200e", "").replace("\u200f", "").replace("\u202f", " ").replace("\xa0", " ").lstrip("\ufeff")
        match = HEADER.match(line)
        if match:
            stamp = match.group("ios") or match.group("android")
            body = match.group("body")
            user, sep, message = body.partition(": ")
            records.append([stamp, user if sep else "group_notification", message if sep else body])
        elif records:
            records[-1][2] += "\n" + line
    df = pd.DataFrame(records, columns=["date", "user", "message"])
    df["date"] = pd.to_datetime(df["date"], format="mixed", dayfirst=True, errors="coerce")
    df = df.dropna(subset=["date"]).reset_index(drop=True)
    df["only_date"] = df["date"].dt.date
    df["year"] = df["date"].dt.year
    df["month_num"] = df["date"].dt.month
    df["month"] = df["date"].dt.month_name()
    df["day"] = df["date"].dt.day
    df["day_name"] = df["date"].dt.day_name()
    df["hour"] = df["date"].dt.hour
    df["minute"] = df["date"].dt.minute
    df["period"] = df["hour"].map(lambda h: f"{h:02d}-{(h+1)%24:02d}")
    return df
