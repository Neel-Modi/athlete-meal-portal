import sys
import pandas as pd

# usage: python3 evaluate_meals.py meals.csv [error_cutoff]
path = sys.argv[1]
cutoff = float(sys.argv[2]) if len(sys.argv) > 2 else 0.20

df = pd.read_csv(path)
df = df[df["source"] == "athlete"].copy()
df["label_kcal"] = pd.to_numeric(df["label_kcal"], errors="coerce")
df = df.dropna(subset=["label_kcal"])
df = df[df["label_kcal"] > 0]

df["gemini_err"] = (df["gemini_kcal"] - df["label_kcal"]).abs() / df["label_kcal"]
df["usda_err"] = (df["usda_kcal"] - df["label_kcal"]).abs() / df["label_kcal"]

# a decision is right when Logged meals are close to the label and flagged meals are not
df["wrong_entry"] = df["usda_err"] > cutoff
# a meal staff approved later was flagged first, so it still counts as flagged
df["flagged"] = df["status"].isin(["Needs review", "Approved"])
df["decision_ok"] = df["flagged"] == df["wrong_entry"]

print(df[["meal_id", "label_kcal", "gemini_kcal", "usda_kcal", "gemini_err", "usda_err", "status", "decision_ok"]]
      .round(2).to_string(index=False))
print()
print("meals:", len(df))
print("Gemini alone, mean abs error: %.1f%%" % (100 * df["gemini_err"].mean()))
print("Gemini + USDA, mean abs error: %.1f%%" % (100 * df["usda_err"].mean()))
print("Gemini alone, median abs error: %.1f%%" % (100 * df["gemini_err"].median()))
print("Gemini + USDA, median abs error: %.1f%%" % (100 * df["usda_err"].median()))
print("Logged / Needs review decision right (cutoff %.0f%%): %d of %d (%.0f%%)"
      % (100 * cutoff, df["decision_ok"].sum(), len(df), 100 * df["decision_ok"].mean()))
print("flagged meals:", int(df["flagged"].sum()), "of which actually off:", int((df["flagged"] & df["wrong_entry"]).sum()))
print("off meals not flagged:", int((~df["flagged"] & df["wrong_entry"]).sum()))
