# Chatroom Server
# EE469 Final Group Project
# Tegbir Lalli, Victor Marcenac
from socket import *
import threading

FORMAT = 'utf-8'

class Server:
    IP = "127.0.0.1"
    # IP = gethostbyname(gethostname())                                              # Sets up the Server IP
    num_connections = 10                                                             # max number of connections
    client_list = []                                                                 # Self object that keeps track of all clients wanting to connect to server
    usernames = {}                                                                   # keeps track of the usernames
    server_socket = socket(AF_INET, SOCK_STREAM)                                     # sets up the server socket
    thread_local = threading.local()                                                 # Helps broadcast navigate sending to only other clients

    def __init__(self, port_num):
        address = (self.IP, port_num)                                                # Initializes an address that corresponds to the port number and IP
        self.server_socket.bind(address)                                             # Binds the server socket to the address
        print(address)                                                               # prints the address which is stated on spec

    def start_server(self):
        self.server_socket.listen(self.num_connections)                              # Listen to connections on the socket
        while True:
            client_socket, client_address = self.server_socket.accept()              # Accept the connections, also returns the client socket and socket address
            self.client_list.append(client_socket)                                   # Append the socket to the ongoing list of sockets (needed for broadcasting)
            print(client_address)                                                    # Print the current address
            threading.Thread(target=self.client_handling, 
                             args=(client_socket, client_address)).start()           # Initialize a thread for each connection

    def broadcast(self, user_message):
        sender_socket = getattr(self.thread_local, 'client_socket', None)            # Checks which thread called it
        for client_socket in list(self.client_list):                                 # Broadcasts to all clients except the one linked to the parent thread
            if client_socket != sender_socket:
                try:
                    client_socket.send(user_message.encode(FORMAT))
                except:
                    break

    def remove_client(self, client_socket):                                          # Removes client when they disconnect
        if client_socket in self.client_list:
            self.client_list.remove(client_socket)
        for address, username in list(self.usernames.items()):
            if self.usernames[address] == username:
                self.usernames.pop(address)

    def client_handling(self, client_socket, client_address):
        self.thread_local.client_socket = client_socket                              # Get client socket and client address of the local thread taken to get internal fields
        self.thread_local.client_address = client_address
        username = client_socket.recv(1024).decode(FORMAT)                           # Get client's username
        self.usernames[client_address] = username
        self.broadcast(f"{self.usernames[client_address]} joined! ")                 # Broadcasts client's username to other clients
        if len(self.usernames) > 1:                                                  # Sends list of connected users
            client_socket.send(f"Users online: {', '.join(self.usernames.values())} \n".encode(FORMAT))
        client_socket.send("You are connected \n".encode(FORMAT))                    # Send connection message
        while True:
            try:                                                                     # Check for messages
                message = client_socket.recv(1024).decode(FORMAT)
                if message:                                                          # Server prints message received
                    print(f"Received message from {username}: {message}")
                    self.broadcast(f"{username}: {message}")                         # Broadcast message to other clients
            except:
                break
        self.remove_client(client_socket)                                            # Remove client (outside of thread)
        self.broadcast(f"{username} left :(")                                        # Broadcasts if a user left
        client_socket.close()                                                        # Close connection and print server message
        print(f"Connection with {client_address} closed")

if __name__ == "__main__":
    port_num = 12345                                                                 # Port Number number
    server = Server(port_num)
    server.start_server()