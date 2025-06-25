# TCP Chatroom Client
# EE469 Final Group Project
# Tegbir Lalli, Victor Marcenac
from socket import *
import threading

FORMAT = 'utf-8'

class Client:
    def __init__(self):
        IP = input("Enter Server IP Address: ")
        port = int(input("Enter Port Number: "))
        self.client_socket = socket(AF_INET, SOCK_STREAM)
        self.client_socket.connect((IP, port))
        username = input("Enter Username: ")
        try:
            self.client_socket.send(username.encode(FORMAT))
        except:
            print("Invalid Connection")

    def message_handling(self):
        while True:
            message = self.client_socket.recv(1024).decode(FORMAT)
            print(message)

    def input_handling(self):
        while True:
            try:
                message = input()                                       # Receive message
                if message:
                    self.client_socket.send(message.encode(FORMAT))
            except:
                break
    
if __name__ == "__main__":
    client = Client()                                                   # Creates client
    if client.client_socket:
        threading.Thread(target=client.message_handling).start()        # Thread to handle incoming messages
        threading.Thread(target=client.input_handling).start()          # Thread to handle outgoing messages