# 🔍 Python Port Scanner

A fast, multithreaded TCP port scanner built with Python. Supports single host scanning, custom port ranges, and full subnet discovery — all from the command line with no external dependencies.

---

## Features

- **Subnet scanning** — scans all 254 hosts on a `/24` network
- **Auto IP detection** — detects your current network automatically
- **Multithreaded** — scans ports concurrently for speed
- **Service detection** — maps open ports to known services (SSH, HTTP, FTP, etc.)
- **CLI interface** — easy to use from the terminal with arguments
- **No external libraries** — pure Python standard library only

---

## Requirements

- Python 3.6+
- No pip installs needed

---

## Usage

### Scan your current network automatically
```bash
python port_scanner.py
```

### Scan a specific subnet
```bash
python port_scanner.py <your-ip>/24
```
> `<your-ip>` can be any IP format — `192.168.x.x`, `10.x.x.x`, `172.x.x.x`, etc. Just pass any IP on your network and it will scan the entire subnet automatically.

### Scan a single host
```bash
python port_scanner.py <target-ip>
```

### Custom port range
```bash
python port_scanner.py <your-ip>/24 -p 1-500
```

---

## Example Output

```
[*] Auto-detected local IP: 192.168.6.105
[*] Discovering live hosts on 192.168.6.0/24 ...
[*] Found 3 live host(s): 192.168.6.1, 192.168.6.5, 192.168.6.20

[*] Scanning 192.168.6.1
[*] Port range: 1 - 1024
[*] Started   : 2026-05-16 10:32:00

[*] Finished  : 2026-05-16 10:32:14

  Target : 192.168.6.1
  Open   : 3 port(s) found
----------------------------------------
  PORT       STATE      SERVICE
  --------   --------   ---------------
  22         OPEN       SSH
  80         OPEN       HTTP
  443        OPEN       HTTPS
----------------------------------------
```

---

## How It Works

1. **Host Discovery** — probes common ports (22, 80, 139, 443, 445) across the subnet to find live devices
2. **Port Scanning** — attempts a TCP connection on each port in the range using `socket.connect_ex()`
3. **Threading** — spawns a thread per port to scan concurrently, controlled by a max thread limit
4. **Service Mapping** — matches open ports against a dictionary of well-known services

---

## Supported Services

| Port | Service   | Port  | Service     |
|------|-----------|-------|-------------|
| 21   | FTP       | 443   | HTTPS       |
| 22   | SSH       | 445   | SMB         |
| 23   | Telnet    | 3306  | MySQL       |
| 25   | SMTP      | 3389  | RDP         |
| 53   | DNS       | 5432  | PostgreSQL  |
| 80   | HTTP      | 8080  | HTTP-Alt    |
| 110  | POP3      | 27017 | MongoDB     |

---

## Disclaimer

This tool is intended for **educational purposes** and for scanning networks **you own or have explicit permission to test**. Unauthorized port scanning may be illegal in your jurisdiction.

---

## License

MIT License — free to use and modify.
