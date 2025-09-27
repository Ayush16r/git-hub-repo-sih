import pandas as pd
from pymongo import MongoClient

# MongoDB setup
client = MongoClient("mongodb+srv://ayush16r:Ayush16r@healxtrail.nlpleiz.mongodb.net/?retryWrites=true&w=majority&appName=HealXtrail")
db = client["mydb"]
symptom_collection = db["symptoms"]

# Load CSV
df = pd.read_csv("data.csv", comment="#")
df = df[df["symptom"].str.lower() != "symptom"]  # remove headers

# Clean
df.columns = df.columns.str.strip().str.lower()
df["symptom"] = df["symptom"].astype(str).str.strip().str.lower()
df["conditions"] = df["conditions"].astype(str).str.replace(";", ",").str.replace("/", ",")
df["conditions"] = df["conditions"].apply(
    lambda x: ", ".join(sorted({c.strip() for c in x.split(",") if c.strip()}))
)
df = df.drop_duplicates(subset=["symptom"])

# Insert into MongoDB
for _, row in df.iterrows():
    doc = {
        "symptom": row["symptom"],
        "conditions": row.get("conditions", ""),
        "severity": row.get("severity", "Unknown"),
        "explanation": row.get("explanation", "No explanation available."),
        "common_treatment": row.get("common_treatment", "No treatment info available.")
    }
    symptom_collection.update_one({"symptom": doc["symptom"]}, {"$set": doc}, upsert=True)

print("✅ CSV data imported to MongoDB successfully.")
