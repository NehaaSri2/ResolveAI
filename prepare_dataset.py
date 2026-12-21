import pandas as pd
from pathlib import Path

# Load the original training and testing datasets
x_train = pd.read_csv("datasets/X_train.csv")
x_test = pd.read_csv("datasets/X_test.csv")
y_train = pd.read_csv("datasets/y_train.csv")
y_test = pd.read_csv("datasets/y_test.csv")

# Combine ticket descriptions with their labels
train = x_train.merge(y_train, on="id")
test = x_test.merge(y_test, on="id")

# Combine both datasets
data = pd.concat([train, test], ignore_index=True)

# Remove missing values
data = data.dropna(subset=["text", "category_truth"])

# Remove the ambiguous ticket description
data = data[
    data["text"] != "[TICKET ID] - New Support Ticket received  - Acesso"
]

# Remove the EOL category because it has only two unique descriptions
data = data[data["category_truth"] != "EOL"]

# Remove duplicate ticket descriptions
data = data.drop_duplicates(subset=["text"], keep="first")

# Keep only the required columns
cleaned_data = data[["text", "category_truth"]].reset_index(drop=True)

# Save the cleaned dataset
output_path = Path("datasets/cleaned_tickets.csv")
cleaned_data.to_csv(output_path, index=False)

# Display dataset summary
print("\nDataset cleaning completed successfully!")
print("----------------------------------------")
print(f"Total unique tickets: {len(cleaned_data)}")
print(f"Number of categories: {cleaned_data['category_truth'].nunique()}")

print("\nCategory distribution:")
print(cleaned_data["category_truth"].value_counts())

print(f"\nSaved to: {output_path}")