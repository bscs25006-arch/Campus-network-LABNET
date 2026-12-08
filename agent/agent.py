"""
LabNet PC agent  (Aisha, task B6)
Runs on a lab PC and checks in with the server every 30 seconds.

Normal use:
  python agent.py --server http://192.168.43.10:8000 --key <PC_KEY>

Fast demo (check in every 5 s):
  python agent.py --server http://192.168.43.10:8000 --key <PC_KEY> --interval 5

Demo helpers, to show each status without waiting:
  --force-logged-in yes|no    pretend someone is (or is not) logged in
  --force-idle SECONDS        pretend nobody has touched the PC for this long
                              (e.g. --force-idle 700 is more than 10 min, so the PC shows free)

Only Python's standard library is needed. psutil is optional (pip install psutil).
"""
import argparse
import json
import socket
import sys
import time
import urllib.error
import urllib.request


def someone_logged_in():
    """True if a user is logged in on this PC. Needs psutil; without it we assume yes."""
    try:
        import psutil
        return len(psutil.users()) > 0
    except Exception:
        return True


def idle_seconds():
    """Seconds since the last key press or mouse move. Works on Windows; 0 elsewhere."""
    if not sys.platform.startswith("win"):
        return 0
    try:
        import ctypes

        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

        info = LASTINPUTINFO()
        info.cbSize = ctypes.sizeof(info)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info))
        milliseconds = ctypes.windll.kernel32.GetTickCount() - info.dwTime
        return int(milliseconds / 1000)
    except Exception:
        return 0


def send_heartbeat(server, key, data):
    """POST the data to /api/v1/heartbeat with the key in the X-PC-Key header."""
    url = server.rstrip("/") + "/api/v1/heartbeat"
    request = urllib.request.Request(
        url,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json", "X-PC-Key": key},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return response.status, json.loads(response.read())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--server", required=True, help="e.g. http://192.168.43.10:8000")
    parser.add_argument("--key", required=True, help="the key shown when the admin registered this PC")
    parser.add_argument("--interval", type=int, default=30, help="seconds between check-ins")
    parser.add_argument("--hostname", default=socket.gethostname())
    parser.add_argument("--force-logged-in", choices=["yes", "no"])
    parser.add_argument("--force-idle", type=int)
    args = parser.parse_args()

    print(f"Agent for {args.hostname} -> {args.server} every {args.interval}s (Ctrl+C to stop)")

    while True:
        # 1. collect the PC's state
        if args.force_logged_in is not None:
            logged_in = (args.force_logged_in == "yes")
        else:
            logged_in = someone_logged_in()

        if args.force_idle is not None:
            idle = args.force_idle
        else:
            idle = idle_seconds()

        data = {"hostname": args.hostname, "user_logged_in": logged_in, "idle_s": idle}
        now = time.strftime("%H:%M:%S")

        # 2. send it and print what the server answered
        try:
            code, body = send_heartbeat(args.server, args.key, data)
            reply = body.get("data") or {}
            print(f"[{now}] sent {data} -> {code}  status={reply.get('status')}  "
                  f"lab={reply.get('lab')}  server saw my IP as {reply.get('ip_seen')}")
        except urllib.error.HTTPError as e:
            print(f"[{now}] server said {e.code}: {e.read().decode()[:120]}")
        except Exception as e:
            print(f"[{now}] could not reach server: {e}")

        # 3. wait, then repeat
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
