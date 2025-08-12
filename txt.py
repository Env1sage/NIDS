# Install necessary packages
!pip install scapy
!pip install joblib
!pip install pandas scikit-learn


# Install Kaggle to download the dataset
!pip install kaggle

# Upload your Kaggle API key (kaggle.json)
from google.colab import files
files.upload()

# Create a directory and move the kaggle.json file there
!mkdir -p ~/.kaggle
!cp kaggle.json ~/.kaggle/

# Download the Network Intrusion Detection Dataset
!kaggle datasets download -d sampadab17/network-intrusion-detection

# Unzip the downloaded dataset
!unzip network-intrusion-detection.zip




# Import necessary libraries
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.preprocessing import StandardScaler
import numpy as np
import os
import joblib

# Load the dataset
train_df = pd.read_csv('/content/Train_data.csv')
test_df = pd.read_csv('/content/Test_data.csv')

# Display the first few rows of the training data
print("Training Data:")
print(train_df.head())

# Display the first few rows of the testing data
print("\nTesting Data:")
print(test_df.head())

# Checking for null values
print("\nNull values in Training Data:")
print(train_df.isnull().sum())

print("\nNull values in Testing Data:")
print(test_df.isnull().sum())

# Step 1: Encoding categorical features
label_encoders = {}
categorical_columns = ['protocol_type', 'service', 'flag']

for column in categorical_columns:
    le = LabelEncoder()
    # Fit the encoder on all unique values from both the training and testing sets
    le.fit(list(train_df[column].unique()) + list(test_df[column].unique()))
    train_df[column] = le.transform(train_df[column])
    test_df[column] = le.transform(test_df[column])  # Use the same encoder
    label_encoders[column] = le
    # Save the encoder
    joblib.dump(le, f'{column}_encoder.pkl')

# Step 2: Splitting the features and target variable from the training data
X = train_df.drop(columns=['class'])  # Assuming 'class' is the target variable
y = train_df['class']

# Step 3: Splitting the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Step 4: Scale the features
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Convert to numpy arrays if needed
X_train = np.array(X_train)
y_train = np.array(y_train)

X_test = np.array(X_test)
y_test = np.array(y_test)

# Save preprocessed data (optional)
path = '/content/drive/MyDrive/path_to_your_dataset'  # Define the path

# Create the directory if it doesn't exist
if not os.path.exists(path):
    os.makedirs(path)

np.save(os.path.join(path, 'X_train.npy'), X_train)
np.save(os.path.join(path, 'y_train.npy'), y_train)
np.save(os.path.join(path, 'X_test.npy'), X_test)
np.save(os.path.join(path, 'y_test.npy'), y_test)

print("\nData preprocessing complete. Ready for model training.")

# Step 5: Train the model
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Step 6: Make predictions
y_pred = model.predict(X_test)

# Step 7: Evaluate the model
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Step 8: Save the model
joblib.dump(model, 'network_intrusion_model.pkl')

# Step 9: Load the trained model and encoders for prediction
model = joblib.load('network_intrusion_model.pkl')

# Load the test data from CSV
test_data_path = '/content/Test_data.csv'
test_df = pd.read_csv(test_data_path)

# Encode categorical features in test data using saved encoders
for column in categorical_columns:
    le = joblib.load(f'{column}_encoder.pkl')
    test_df[column] = le.transform(test_df[column])  # Transform the column

# Prepare input features for prediction
feature_columns = ['duration', 'protocol_type', 'service', 'flag', 'src_bytes', 'dst_bytes',
                   'land', 'wrong_fragment', 'urgent', 'hot', 'num_failed_logins',
                   'logged_in', 'num_compromised', 'root_shell', 'su_attempted',
                   'num_root', 'num_file_creations', 'num_shells', 'num_access_files',
                   'num_outbound_cmds', 'is_host_login', 'is_guest_login', 'count',
                   'srv_count', 'serror_rate', 'srv_serror_rate', 'rerror_rate',
                   'srv_rerror_rate', 'same_srv_rate', 'diff_srv_rate',
                   'srv_diff_host_rate', 'dst_host_count', 'dst_host_srv_count',
                   'dst_host_same_srv_rate', 'dst_host_diff_srv_rate',
                   'dst_host_same_src_port_rate', 'dst_host_srv_diff_host_rate',
                   'dst_host_serror_rate', 'dst_host_srv_serror_rate',
                   'dst_host_rerror_rate', 'dst_host_srv_rerror_rate']

X_test = test_df[feature_columns]

# Display the shape of the test data used for prediction
print("Test Data for Prediction Shape: ", X_test.shape)

# Function to simulate monitoring network traffic
def monitor_network_traffic(model, X_test):
    sample_index = np.random.randint(0, X_test.shape[0])
    sample_data = X_test[sample_index].reshape(1, -1)  # Reshape for prediction
    
    # Predict the class
    prediction = model.predict(sample_data)
    
    # Output the prediction result
    if prediction[0] == 1:  # Assuming '1' is 'anomaly' and '0' is 'normal'
        alert_message = "Intrusion Alert! Potential Attack Detected."
    else:
        alert_message = "Network is Secure."
    
    print(f"Sample Index: {sample_index}, Prediction: {prediction[0]}, Message: {alert_message}")




import time # Add this line to import the time module

def monitor_network_traffic(model, X_test):
    # Generates a random integer from 0 (inclusive) to the number of rows in X_test (exclusive)
    sample_index = np.random.randint(0, len(X_test)) 
    
    # Access the row using .iloc[] for integer-location based indexing 
    sample_data = X_test.iloc[sample_index].values.reshape(1, -1)  
    
    # Predict the class
    prediction = model.predict(sample_data)
    
    # Output the prediction result
    if prediction[0] == 1:  # Assuming '1' is 'anomaly' and '0' is 'normal'
        alert_message = "Intrusion Alert! Potential Attack Detected."
    else:
        alert_message = "Network is Secure."
    
    print(f"Sample Index: {sample_index}, Prediction: {prediction[0]}, Message: {alert_message}")


# Example of monitoring network traffic
monitor_network_traffic(model, X_test)

# Simulate continuous monitoring
for _ in range(5):  # Monitor 5 times
    monitor_network_traffic(model, X_test)
    time.sleep(2)  # Sleep for 2 seconds between checks