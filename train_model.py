import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

data = {
    'failed_attempts': [1, 3, 10, 20, 45, 51],
    'login_frequency': [10, 8, 6, 3, 1, 0],
    'avg_session_duration': [15, 14, 12, 8, 4, 1],          # minutes
    'device_change_count': [0, 1, 1, 2, 3, 5],              # how often device/browser changed
    'location_variance': [0, 0.1, 0.2, 0.5, 0.8, 0.9],      # 0 = consistent, 1 = very erratic
    'time_since_last_login': [1, 2, 3, 5, 7, 10],           # days
    'suspicious_activity_score': [0.1, 0.2, 0.3, 0.6, 0.8, 0.95],  # 0–1 based on heuristics
    'is_trusted': [1, 1, 1, 0, 0, 0]  # Label
}

df = pd.DataFrame(data)

X = df.drop(columns=['is_trusted'])
y = df['is_trusted']

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

with open('trust_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print(" Random Forest trust model trained and saved as trust_model.pkl")
