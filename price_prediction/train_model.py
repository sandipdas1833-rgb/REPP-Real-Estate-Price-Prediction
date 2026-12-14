import numpy as np
from sklearn.linear_model import LinearRegression
import joblib

# Generate synthetic data: area (sq ft) → price (₹)
np.random.seed(42)
area = np.random.randint(500, 3000, 1000).reshape(-1, 1)
price = area * 5000 + np.random.normal(0, 200000, 1000)

# Train a simple linear regression model
model = LinearRegression()
model.fit(area, price)

# Save the model to a file
joblib.dump(model, 'price_model.pkl')
print("✅ Model saved as 'price_model.pkl'")