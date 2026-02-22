import pickle
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, confusion_matrix

with open('trust_model.pkl', 'rb') as f:
    model = pickle.load(f)

device_log = {
    '192.168.1.2': {'failed_attempts': 3, 'login_frequency': 8, 'avg_session_duration': 14,
                    'device_change_count': 1, 'location_variance': 0.1, 'time_since_last_login': 2,
                    'suspicious_activity_score': 0.2, 'actual_trustworthy': 1},  # Added actual label
    '192.168.1.3': {'failed_attempts': 10, 'login_frequency': 6, 'avg_session_duration': 12,
                    'device_change_count': 1, 'location_variance': 0.2, 'time_since_last_login': 3,
                    'suspicious_activity_score': 0.3, 'actual_trustworthy': 1},  # Added actual label
    '192.168.1.4': {'failed_attempts': 45, 'login_frequency': 1, 'avg_session_duration': 4,
                    'device_change_count': 3, 'location_variance': 0.8, 'time_since_last_login': 7,
                    'suspicious_activity_score': 0.8, 'actual_trustworthy': 0},  # Added actual label
    '192.168.1.5': {'failed_attempts': 1, 'login_frequency': 10, 'avg_session_duration': 15,
                    'device_change_count': 0, 'location_variance': 0.0, 'time_since_last_login': 1,
                    'suspicious_activity_score': 0.1, 'actual_trustworthy': 1},  # Added actual label
    '192.168.1.6': {'failed_attempts': 51, 'login_frequency': 0, 'avg_session_duration': 1,
                    'device_change_count': 5, 'location_variance': 0.9, 'time_since_last_login': 10,
                    'suspicious_activity_score': 0.95, 'actual_trustworthy': 0}   # Added actual label
}

df_test = pd.DataFrame([
    {'ip': ip, **data} for ip, data in device_log.items()
])

features = ['failed_attempts', 'login_frequency', 'avg_session_duration',
            'device_change_count', 'location_variance',
            'time_since_last_login', 'suspicious_activity_score']
X_test = df_test[features]
print("1 : Trusted ; 0 : Untrusted")

df_test['predicted_trustworthy'] = model.predict(X_test)

print("\n--- Enhanced Trust Score Predictions ---")
print(df_test[['ip'] + features + ['predicted_trustworthy']])

plt.figure(figsize=(8, 6))
sns.countplot(x='predicted_trustworthy', data=df_test)
plt.title('Distribution of Predicted Trustworthiness')
plt.xlabel('Predicted Trustworthy (0: Untrusted, 1: Trusted)')
plt.ylabel('Number of Devices')
plt.xticks([0, 1], ['Untrusted', 'Trusted'])
plt.tight_layout()
plt.show()

if 'actual_trustworthy' in df_test.columns:
    accuracy = accuracy_score(df_test['actual_trustworthy'], df_test['predicted_trustworthy'])
    print(f"\nAccuracy of the model: {accuracy:.2f}")

    # Confusion Matrix
    cm = confusion_matrix(df_test['actual_trustworthy'], df_test['predicted_trustworthy'])
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Untrusted', 'Trusted'], yticklabels=['Untrusted', 'Trusted'])
    plt.title('Confusion Matrix')
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.tight_layout()
    plt.show()
else:
    print("\n'actual_trustworthy' data not available for accuracy evaluation.")