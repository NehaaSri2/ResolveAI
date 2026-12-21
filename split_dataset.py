import pandas as pd
from sklearn.model_selection import train_test_split

# Load cleaned dataset
data = pd.read_csv("datasets/cleaned_tickets.csv")

# Separate input text and target labels
X = data["text"]
y = data["category_truth"]

# Split into 80% training and 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Save the split datasets
train_data = pd.DataFrame({
    "text": X_train,
    "category_truth": y_train
})

test_data = pd.DataFrame({
    "text": X_test,
    "category_truth": y_test
})

train_data.to_csv("datasets/train_tickets.csv", index=False)
test_data.to_csv("datasets/test_tickets.csv", index=False)

# Display results
print("\nDataset splitting completed!")
print("--------------------------------")
print(f"Total records: {len(data)}")
print(f"Training records: {len(train_data)}")
print(f"Testing records: {len(test_data)}")

print("\nTraining category distribution:")
print(y_train.value_counts())

print("\nTesting category distribution:")
print(y_test.value_counts())

print("\nSaved train_tickets.csv and test_tickets.csv successfully!")