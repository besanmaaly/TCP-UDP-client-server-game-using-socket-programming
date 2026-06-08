# client.py
import socket
import threading
import time

TCP_PORT = 6000
UDP_PORT = 6001
SERVER_ADDR = '127.0.0.1'  # أو استبدله بعنوان الخادم

def tcp_listener(tcp_sock):
    while True:
        try:
            data = tcp_sock.recv(1024)
            if not data:
                break
            print("[TCP SERVER]:", data.decode())
        except:
            break

def udp_listener(udp_sock):
    while True:
        try:
            data, _ = udp_sock.recvfrom(1024)
            print("[UDP SERVER]:", data.decode())
        except:
            break

def main():
    username = input("Enter your username: ")

    # TCP setup
    tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_sock.connect((SERVER_ADDR, TCP_PORT))
    print("[TCP] Connected to server")

    # UDP setup
    udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_sock.bind(('', 0))  # random available port

    threading.Thread(target=tcp_listener, args=(tcp_sock,), daemon=True).start()
    threading.Thread(target=udp_listener, args=(udp_sock,), daemon=True).start()

    # Initial TCP handshake
    data = tcp_sock.recv(1024).decode()
    print("[TCP SERVER]:", data)

    while True:
        if data.lower().startswith("welcome"):
            join_cmd = f"JOIN {username}"
            tcp_sock.sendall(join_cmd.encode())
        elif "JOIN" in data or "again" in data:
            username = input("Enter a different username: ")
            join_cmd = f"JOIN {username}"
            tcp_sock.sendall(join_cmd.encode())
        break

    # Guess loop
    while True:
        try:
            guess = input("Enter your guess (or 'exit' to quit): ")
            if guess.lower() == 'exit':
                print("Exiting game.")
                break

            msg = f"{username} {guess}"
            udp_sock.sendto(msg.encode(), (SERVER_ADDR, UDP_PORT))

            time.sleep(0.5)

        except KeyboardInterrupt:
            break

    tcp_sock.close()
    udp_sock.close()

if __name__ == '__main__':
    main()
