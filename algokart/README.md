## Simple TCP Chat Server (Standard Library Only)

A minimal multi-user TCP chat server using only the Python standard library. No HTTP, no database. Multiple users can connect, log in with a username, and chat in real time.

### Features
- **Port 4000 by default**; configurable with `--port` or `PORT` env var
- **Login**: `LOGIN <username>` with uniqueness check
- **Broadcast messaging**: `MSG <text>` → `MSG <username> <text>` to all users
- **Disconnect notifications**: `INFO <username> disconnected`



### Requirements
- Python 3.8+

### Run the server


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
Use  `telnet` from two terminals.

- Windows options:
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





