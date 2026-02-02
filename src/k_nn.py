import sys
print(sys.version)
import numpy as np
import matplotlib.pyplot as plt
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# Step 1: Create a dataset (RGB values and their corresponding color labels)
color_samples = {
    "red": [(255, 0, 0), (200, 30, 30), (220, 40, 40)],
    "green": [(0, 255, 0), (30, 200, 30), (40, 220, 40)],
    "blue": [(0, 0, 255), (30, 30, 200), (40, 40, 220)],
    "yellow": [(255, 255, 0), (200, 200, 30), (220, 220, 40)],
    "pink": [(255, 105, 180), (250, 120, 190), (255, 130, 200)]
}

X = []  # RGB values
y = []  # Corresponding labels

for color, samples in color_samples.items():
    for sample in samples:
        X.append(sample)
        y.append(color)

X = np.array(X)
y = np.array(y)

# Step 2: Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Step 3: Train K-NN classifier
k = 3  # Choose an odd k to avoid ties
knn = KNeighborsClassifier(n_neighbors=k, metric="euclidean")
knn.fit(X_train, y_train)

# Step 4: Test accuracy
y_pred = knn.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {accuracy * 100:.2f}%")

# Step 5: Classify a new RGB reading
def get_predicted_color(new_sample):
    predicted_color = knn.predict(new_sample)
    print(f"Predicted Color: {predicted_color[0]}")
    return predicted_color[0]
