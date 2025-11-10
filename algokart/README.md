## Simple TCP Chat Server (Standard Library Only)

A minimal multi-user TCP chat server using only the Python standard library. No HTTP, no database. Multiple users can connect, log in with a username, and chat in real time.

### Features
- **Port 4000 by default**; configurable with `--port` or `PORT` env var
- **Concurrent clients** using threads (tested for 5–10+ users)
- **Login**: `LOGIN <username>` with uniqueness check
- **Broadcast messaging**: `MSG <text>` → `MSG <username> <text>` to all users
- **Disconnect notifications**: `INFO <username> disconnected`

Optional features like WHO/DM/Idle/PING-PONG are intentionally not implemented per instructions.

### Requirements
- Python 3.8+

### Run the server

```bash
cd algokart
python server.py
```

- By default, it listens on `0.0.0.0:4000`.
- To change port:
  - Command line: `python server.py --port 5000`
  - Environment variable: `PORT=5000 python server.py`

On Windows (PowerShell):
```powershell
cd algokart
py server.py
# or
py server.py --port 5000
# or using env var:
$env:PORT=5000; py server.py
```

### Connect as a client
Use `nc` (netcat) or `telnet` from two terminals.

- macOS/Linux:
```bash
nc localhost 4000
```

- Windows options:
  - If you have Chocolatey: `choco install nmap` (for `ncat`) or `choco install netcat` then `ncat localhost 4000` or `nc localhost 4000`
  - Or enable Telnet Client (Windows Feature) and use: `telnet localhost 4000`

### Protocol
- First message must be:
  - `LOGIN <username>`
  - If taken → `ERR username-taken`
  - If accepted → `OK`
- After login:
  - Send: `MSG <text>`
  - Everyone receives: `MSG <username> <text>`
- On disconnect:
  - Others receive: `INFO <username> disconnected`

Whitespace is normalized; extra spaces/newlines are handled gracefully.

### Example Interaction

Terminal A:
```text
$ nc localhost 4000
LOGIN Naman
OK
MSG hi everyone!
MSG how are you?
```

Terminal B:
```text
$ nc localhost 4000
LOGIN Yudi
OK
MSG hello Naman!
```

What A sees:
```text
MSG Yudi hello Naman!
```

What B sees:
```text
MSG Naman hi everyone!
MSG Naman how are you?
```

If A disconnects, B sees:
```text
INFO Naman disconnected
```

### Files
- `server.py` — Chat server implementation.

### Screen Recording (Compulsory)
Record a 1–2 minute video showing:
1) Starting the server
2) Two clients connecting and chatting
3) One client disconnecting and the other seeing the `INFO` message

Include the video link here:

```
[Your recording link]
```

### Notes
- Uses only Python standard library sockets and threads.
- If you bind to a non-localhost address, ensure your firewall allows the chosen port.


