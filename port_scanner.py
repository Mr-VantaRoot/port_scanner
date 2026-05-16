import socket
import sys
import threading
import argparse
from datetime import datetime

COMMON_SERVICES = {
    21:   "FTP",
    22:   "SSH",
    23:   "Telnet",
    25:   "SMTP",
    53:   "DNS",
    80:   "HTTP",
    110:  "POP3",
    135:  "MS RPC",
    139:  "NetBIOS",
    143:  "IMAP",
    443:  "HTTPS",
    445:  "SMB",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    6379: "Redis",
    8080: "HTTP-Alt",
    8443: "HTTPS-Alt",
    27017:"MongoDB",
}

lock = threading.Lock()


def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        print("[ERROR] Could not detect local IP. Are you connected to a network?")
        sys.exit(1)


def scan_port(host, port, timeout=1.0):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            return s.connect_ex((host, port)) == 0
    except socket.error:
        return False


def resolve_host(host):
    try:
        return socket.gethostbyname(host)
    except socket.gaierror:
        print(f"[ERROR] Cannot resolve host: {host}")
        sys.exit(1)


def run_scanner(host, start_port=1, end_port=1024, max_threads=100):
    ip = resolve_host(host)
    open_ports = []

    print(f"\n[*] Scanning {ip}")
    print(f"[*] Port range: {start_port} - {end_port}")
    print(f"[*] Started   : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    def worker(port):
        if scan_port(ip, port):
            service = COMMON_SERVICES.get(port, "Unknown")
            with lock:
                open_ports.append((port, service))

    threads = []
    for port in range(start_port, end_port + 1):
        while threading.active_count() > max_threads:
            pass
        t = threading.Thread(target=worker, args=(port,), daemon=True)
        threads.append(t)
        t.start()
        if port % 100 == 0:
            print(f"  [~] Scanning port {port}...", end="\r")

    for t in threads:
        t.join()

    sorted_ports = sorted(open_ports, key=lambda x: x[0])
    print(f"\n[*] Finished  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\n  Target : {ip}")
    print(f"  Open   : {len(sorted_ports)} port(s) found")
    print("-" * 40)
    if sorted_ports:
        print(f"  {'PORT':<10} {'STATE':<10} {'SERVICE'}")
        print(f"  {'-'*8:<10} {'-'*8:<10} {'-'*15}")
        for port, service in sorted_ports:
            print(f"  {port:<10} {'OPEN':<10} {service}")
    else:
        print("  No open ports found.")
    print("-" * 40)


def discover_hosts(prefix):
    live_hosts = []
    host_lock = threading.Lock()

    def check_host(ip):
        for port in [22, 80, 135, 139, 443, 445]:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(0.5)
                    if s.connect_ex((ip, port)) == 0:
                        with host_lock:
                            live_hosts.append(ip)
                        return
            except:
                pass

    threads = []
    for i in range(1, 255):
        ip = f"{prefix}.{i}"
        t = threading.Thread(target=check_host, args=(ip,), daemon=True)
        threads.append(t)
        t.start()
    for t in threads:
        t.join()

    return sorted(live_hosts, key=lambda x: int(x.split(".")[-1]))


def scan_subnet(base_ip, start_port=1, end_port=1024, max_threads=100):
    prefix = ".".join(base_ip.split(".")[:3])
    print(f"\n[*] Discovering live hosts on {prefix}.0/24 ...")

    live_hosts = discover_hosts(prefix)
    print(f"[*] Found {len(live_hosts)} live host(s): {', '.join(live_hosts)}")

    for host in live_hosts:
        run_scanner(host, start_port, end_port, max_threads)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Port Scanner")
    parser.add_argument("target", nargs="?", help="IP, hostname, or subnet (e.g. 192.168.1.5 or 192.168.1.0/24)")
    parser.add_argument("-p", "--ports", default="1-1024", help="Port range e.g. 1-1024")
    args = parser.parse_args()

    start_port, end_port = map(int, args.ports.split("-"))

    if args.target is None or "/24" in str(args.target):
        if args.target is None:
            local_ip = get_local_ip()
            print(f"[*] Auto-detected local IP: {local_ip}")
        else:
            local_ip = args.target.replace("/24", "")
        scan_subnet(local_ip, start_port, end_port)
    else:
        run_scanner(args.target, start_port, end_port)
