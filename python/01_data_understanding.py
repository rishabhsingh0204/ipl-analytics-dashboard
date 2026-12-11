import pandas as pd

matches = pd.read_csv("data/raw/matches.csv")

deliveries = pd.read_csv("data/raw/deliveries.csv")

print(matches.head())
print(deliveries.head())

print("Matches Shape:", matches.shape)
print("Deliveries Shape:", deliveries.shape)