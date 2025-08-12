from scapy.all import *
import pickle
import numpy as np

# Load your trained model
with open('trained_model.pkl', 'rb') as model_file:
    model = pickle.load(model_file)

# Global variable to control sniffing
sniffing = False

def preprocess_ip(ip):
    return [int(octet) for octet in ip.split('.')]

def process_packet(packet, socketio):
    try:
        if IP in packet:
            ip_src = packet[IP].src
            ip_dst = packet[IP].dst
            
            # Process the source and destination IPs
            src_features = preprocess_ip(ip_src)
            dst_features = preprocess_ip(ip_dst)

            # Collect other features (you can add more if necessary)
            other_features = [packet[TCP].sport, packet[TCP].dport]

            # Create a feature array
            features = src_features + dst_features + other_features

            # Make a prediction
            prediction = model.predict([features])

            # Emit alert via SocketIO
            if prediction[0] == 1:  # Assuming 1 indicates an attack
                socketio.emit('alert', {'message': f"Alert: Possible attack detected from {ip_src} to {ip_dst}"})
                print(f"Alert: Possible attack detected from {ip_src} to {ip_dst}")

    except Exception as e:
        print(f"Error processing packet: {e}")

def start_sniffing(socketio):
    global sniffing
    sniffing = True
    print("Starting packet sniffing...")
    scapy.sniff(prn=lambda packet: process_packet(packet, socketio), store=0)

def stop_sniffing():
    global sniffing
    sniffing = False
    print("Stopping packet sniffing...")
    # Scapy does not provide a direct way to stop sniffing
    # You might need to implement a mechanism to handle stopping in your own way
