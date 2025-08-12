# Import necessary libraries
import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import torch
from transformers import LlamaForSequenceClassification, LlamaTokenizer, Trainer, TrainingArguments
import joblib

# Function to load dataset
def load_dataset(file_path):
    """
    Load any dataset and return as a pandas DataFrame.
    Assumes CSV format. For other formats, additional handlers can be added.
    """
    return pd.read_csv(file_path)

# Function to preprocess the dataset
def preprocess_data(df, target_column=None):
    """
    Preprocess the dataset by handling categorical features and scaling numeric features.
    - Dynamically detects categorical columns and applies label encoding.
    - Scales numeric features.
    """
    # Identify categorical and numerical columns
    categorical_columns = df.select_dtypes(include=['object']).columns.tolist()
    numerical_columns = df.select_dtypes(include=[np.number]).columns.tolist()

    # Label Encoding for categorical columns
    label_encoders = {}
    for column in categorical_columns:
        le = LabelEncoder()
        df[column] = le.fit_transform(df[column])
        label_encoders[column] = le
        # Save encoder for future use
        joblib.dump(le, f'{column}_encoder.pkl')

    # Standardize numerical features
    scaler = StandardScaler()
    df[numerical_columns] = scaler.fit_transform(df[numerical_columns])
    joblib.dump(scaler, 'scaler.pkl')

    # If target column is provided, split features and target
    if target_column:
        X = df.drop(columns=[target_column])
        y = df[target_column]
        return X, y, label_encoders
    return df, label_encoders

# Function to tokenize the dataset for the model
def tokenize_data(X, tokenizer, max_length=128):
    """
    Tokenizes the dataset using the specified tokenizer for the model.
    Converts each row of features into a text format.
    """
    # Convert each row into a string format (e.g., JSON)
    inputs = X.apply(lambda row: row.to_json(), axis=1).tolist()
    
    # Tokenize the input strings
    encoding = tokenizer(inputs, truncation=True, padding=True, max_length=max_length, return_tensors="pt")
    return encoding

# Custom dataset class for PyTorch
class UniversalDataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels=None):
        self.encodings = encodings
        self.labels = labels

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        if self.labels is not None:
            item['labels'] = torch.tensor(self.labels[idx])
        return item

    def __len__(self):
        return len(self.encodings['input_ids'])

# Function to load the model and tokenizer
def load_model():
    """
    Loads the LlamaForSequenceClassification model and tokenizer from Hugging Face.
    """
    model = LlamaForSequenceClassification.from_pretrained("meta-llama/Llama-3.2")
    tokenizer = LlamaTokenizer.from_pretrained("meta-llama/Llama-3.2")
    return model, tokenizer

# Function to train the model
def train_model(X_train, y_train, model, tokenizer):
    """
    Trains the model on the tokenized dataset and saves the trained model.
    """
    # Tokenize the training data
    train_encodings = tokenize_data(X_train, tokenizer)

    # Create dataset
    train_dataset = UniversalDataset(train_encodings, labels=y_train)

    # Define training arguments
    training_args = TrainingArguments(
        output_dir='./results',          # Output directory
        per_device_train_batch_size=16,  # Batch size for training
        num_train_epochs=3,              # Number of epochs
        logging_dir='./logs',            # Directory for logs
        logging_steps=10,
        save_steps=1000,
        save_total_limit=2,              # Limit the total amount of checkpoints
        evaluation_strategy="no"         # No evaluation strategy in this case
    )

    # Initialize Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset
    )

    # Train the model
    trainer.train()

    # Save the model
    model.save_pretrained('./trained_model')
    tokenizer.save_pretrained('./trained_model')

# Function to predict using the model
def predict(model, tokenizer, X_test):
    """
    Uses the trained model to make predictions on the test dataset.
    """
    test_encodings = tokenize_data(X_test, tokenizer)
    test_dataset = UniversalDataset(test_encodings)
    
    # Make predictions
    predictions = model(**test_encodings)
    return predictions.logits.argmax(dim=1).cpu().numpy()

# Universal monitoring function
def monitor_network_traffic(model, tokenizer, X_test):
    sample_index = np.random.randint(0, X_test.shape[0])
    sample_data = X_test.iloc[sample_index:sample_index+1]  # Select a random row

    # Predict the class
    prediction = predict(model, tokenizer, sample_data)

    # Output the prediction result
    if prediction[0] == 1:  # Assuming '1' is 'anomaly' and '0' is 'normal'
        alert_message = "Intrusion Alert! Potential Attack Detected."
    else:
        alert_message = "Network is Secure."

    print(f"Sample Index: {sample_index}, Prediction: {prediction[0]}, Message: {alert_message}")

# Main function to run the entire process
def main(dataset_path, target_column):
    # Load the dataset
    df = load_dataset(dataset_path)

    # Preprocess the data
    X, y, _ = preprocess_data(df, target_column=target_column)

    # Split the data into training and test sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Load the model and tokenizer
    model, tokenizer = load_model()

    # Train the model
    train_model(X_train, y_train, model, tokenizer)

    # Monitor network traffic (example prediction)
    monitor_network_traffic(model, tokenizer, X_test)

# Example usage
dataset_path = 'APA-DDoS-Dataset.csv'  # Path to your dataset
target_column = 'class'  # The target column (adjust based on your dataset)
main(dataset_path, target_column)
