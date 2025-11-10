import os
import sys
import socket
import threading
import argparse
from typing import Dict, Optional


class ClientConnection:
	"""
	Holds per-client state needed for safe concurrent writes.
	"""
	def __init__(self, sock: socket.socket, address: str):
		self.sock = sock
		self.address = address
		self.write_lock = threading.Lock()

	def send_line(self, line: str) -> bool:
		"""
		Send a single line (with newline) to this client.
		Returns False if the send fails.
		"""
		data = (line.rstrip("\r\n") + "\n").encode("utf-8", errors="replace")
		try:
			with self.write_lock:
				self.sock.sendall(data)
			return True
		except OSError:
			return False


class ChatServer:
	def __init__(self, host: str, port: int):
		self.host = host
		self.port = port
		self.server_sock: Optional[socket.socket] = None
		# Map usernames to client connections
		self.username_to_client: Dict[str, ClientConnection] = {}
		self.users_lock = threading.Lock()
		self.stop_event = threading.Event()

	def start(self) -> None:
		self.server_sock = socket.create_server((self.host, self.port), reuse_port=False)
		self.server_sock.listen()
		print(f"Chat server listening on {self.host}:{self.port}", flush=True)

		try:
			while not self.stop_event.is_set():
				try:
					self.server_sock.settimeout(1.0)
					client_sock, addr = self.server_sock.accept()
				except socket.timeout:
					continue
				except OSError:
					# Socket closed
					break

				address_str = f"{addr[0]}:{addr[1]}"
				client_sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
				thread = threading.Thread(
					target=self.handle_client,
					args=(client_sock, address_str),
					daemon=True,
				)
				thread.start()
		finally:
			self.shutdown()

	def shutdown(self) -> None:
		self.stop_event.set()
		if self.server_sock:
			try:
				self.server_sock.close()
			except OSError:
				pass
		# Close all client sockets
		with self.users_lock:
			for client in list(self.username_to_client.values()):
				try:
					client.sock.close()
				except OSError:
					pass
			self.username_to_client.clear()

	def broadcast(self, line: str) -> None:
		"""
		Send a line to all connected users.
		Failures are tolerated; dead sockets will be cleaned up elsewhere.
		"""
		with self.users_lock:
			# Create a list copy to avoid iteration issues during sends
			targets = list(self.username_to_client.values())
		for client in targets:
			client.send_line(line)

	def handle_client(self, client_sock: socket.socket, address_str: str) -> None:
		username: Optional[str] = None
		client = ClientConnection(client_sock, address_str)
		reader = client_sock.makefile("r", encoding="utf-8", newline="\n")

		try:
			# Expect LOGIN <username> as the first message
			first_line = reader.readline()
			if not first_line:
				return
			line = first_line.strip()

			if not line.upper().startswith("LOGIN "):
				client.send_line("ERR expected-login")
				return

			requested_username = line[6:].strip()
			# Collapse inner whitespace and enforce non-empty
			requested_username = " ".join(requested_username.split())
			if not requested_username:
				client.send_line("ERR expected-login")
				return

			with self.users_lock:
				if requested_username in self.username_to_client:
					client.send_line("ERR username-taken")
					return
				# Reserve username
				self.username_to_client[requested_username] = client
				username = requested_username

			client.send_line("OK")

			# Main loop for messages
			while True:
				raw = reader.readline()
				if not raw:
					# Disconnected
					return
				msg = raw.strip()
				if not msg:
					continue

				if msg.upper().startswith("MSG "):
					text = msg[4:].strip()
					# normalize whitespace
					text = " ".join(text.split())
					if not text:
						continue
					self.broadcast(f"MSG {username} {text}")
				else:
					# Ignore unknown commands silently (spec only requires core commands)
					continue
		finally:
			# Cleanup on disconnect
			if username:
				with self.users_lock:
					if username in self.username_to_client and self.username_to_client[username] is client:
						del self.username_to_client[username]
				# Inform remaining users
				self.broadcast(f"INFO {username} disconnected")
			try:
				reader.close()
			except Exception:
				pass
			try:
				client_sock.close()
			except Exception:
				pass


def parse_port_from_args_and_env(argv: list) -> int:
	parser = argparse.ArgumentParser(description="Simple TCP Chat Server")
	parser.add_argument(
		"--port",
		type=int,
		default=None,
		help="Port to listen on (default 4000 or $PORT)",
	)
	args = parser.parse_args(argv)
	if args.port is not None:
		return args.port
	env_port = os.getenv("PORT")
	if env_port:
		try:
			return int(env_port)
		except ValueError:
			print(f"Warning: invalid PORT env '{env_port}', defaulting to 4000", file=sys.stderr)
	return 4000


def main() -> None:
	port = parse_port_from_args_and_env(sys.argv[1:])
	server = ChatServer(host="0.0.0.0", port=port)
	try:
		server.start()
	except KeyboardInterrupt:
		print("\nShutting down server...", flush=True)
	finally:
		server.shutdown()


if __name__ == "__main__":
	main()


