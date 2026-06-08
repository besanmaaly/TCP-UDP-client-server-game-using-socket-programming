# server.py
import socket
import threading
import random
import time

TCP_PORT = 6000
UDP_PORT = 6001
SERVER_NAME = '0.0.0.0'
MIN_PLAYERS = 2
MAX_PLAYERS = 4
GUESS_TIMEOUT = 10
GAME_DURATION = 60
NUMBER_RANGE = (1, 100)

players = {}
player_addrs = {}
guess_lock = threading.Lock()
winner_declared = False
secret_number = None
tcp_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def broadcast_tcp(message):
    for conn in players.values():
        conn.sendall(message.encode())

def handle_client(conn, addr):
    global players
    try:
        conn.sendall("Welcome! Enter JOIN <username>: ".encode())
        while True:
            data = conn.recv(1024).decode().strip()
            if data.startswith("JOIN"):
                username = data.split()[1]
                if username in players:
                    conn.sendall("Username taken. Try again.\nJOIN <username>: ".encode())
                else:
                    players[username] = conn
                    print(f"{username} joined from {addr}")
                    conn.sendall(f"Welcome {username}, waiting for others...\n".encode())
                    break

        if len(players) >= MIN_PLAYERS:
            broadcast_tcp("Game started with: " + ", ".join(players.keys()) + f"\nGuess a number between {NUMBER_RANGE[0]} and {NUMBER_RANGE[1]}\n")
            start_game()

    except Exception as e:
        print(f"Error with client {addr}: {e}")
        conn.close()

def start_game():
    global secret_number, winner_declared
    secret_number = random.randint(*NUMBER_RANGE)
    winner_declared = False

    print(f"[GAME] Secret number is {secret_number}")

    game_start_time = time.time()

    def listen_for_guesses():
        global winner_declared
        while not winner_declared and time.time() - game_start_time < GAME_DURATION:
            try:
                udp_sock.settimeout(GUESS_TIMEOUT)
                data, addr = udp_sock.recvfrom(1024)
                guess_msg = data.decode().strip().split()
                if len(guess_msg) == 2:
                    username, guess = guess_msg[0], int(guess_msg[1])
                    with guess_lock:
                        if guess < NUMBER_RANGE[0] or guess > NUMBER_RANGE[1]:
                            udp_sock.sendto("Out of bounds!".encode(), addr)
                        elif guess < secret_number:
                            udp_sock.sendto("Higher".encode(), addr)
                        elif guess > secret_number:
                            udp_sock.sendto("Lower".encode(), addr)
                        else:
                            udp_sock.sendto("Correct!".encode(), addr)
                            winner_declared = True
                            broadcast_tcp(f"{username} wins! The number was {secret_number}\n")
                            break
            except socket.timeout:
                continue

    threading.Thread(target=listen_for_guesses, daemon=True).start()


def main():
    tcp_sock.bind((SERVER_NAME, TCP_PORT))
    tcp_sock.listen()
    print(f"[TCP] Server listening on {TCP_PORT}")

    udp_sock.bind((SERVER_NAME, UDP_PORT))
    print(f"[UDP] Server listening on {UDP_PORT}")

    while True:
        conn, addr = tcp_sock.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == '__main__':
    main()
