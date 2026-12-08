"""
Fill a demo campus with many simulated PCs  (Aisha, task B6)

On Linux every address in 127.0.0.0/8 is loopback, so we can send check-ins FROM
127.0.1.5, 127.0.1.70 and so on. The server then places each fake PC in the right lab
from its IP alone, just like a real PC.

Steps:
  1. as admin: set the campus block to 127.0.1.0/24, add labs, run POST /admin/plan
  2. python sim_pcs.py --admin admin@itu.edu.pk --password StrongPass123

On Windows, binding a 127.x source address may not work. Then use the two-laptop demo.
"""
import argparse
import http.client
import http.cookiejar
import ipaddress
import json
import random
import time
import urllib.parse
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument("--server", default="http://127.0.0.1:8000")
parser.add_argument("--admin", required=True, help="admin email")
parser.add_argument("--password", required=True, help="admin password")
parser.add_argument("--per-lab", type=int, default=5, help="fake PCs per lab")
parser.add_argument("--interval", type=int, default=10, help="seconds between rounds")
args = parser.parse_args()

# a cookie jar keeps the login cookie between requests
cookies = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies))


def call_api(method, path, body=None):
    data = None
    if body is not None:
        data = json.dumps(body).encode()
    request = urllib.request.Request(args.server + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
    with opener.open(request, timeout=10) as response:
        return json.loads(response.read())["data"]


# 1. log in as admin and get the planned labs
call_api("POST", "/api/v1/auth/login", {"email": args.admin, "password": args.password})

labs = []
for lab in call_api("GET", "/api/v1/admin/labs"):
    if lab["subnet"]:
        labs.append(lab)

if not labs:
    raise SystemExit("No planned labs. Set the campus block, add labs and run POST /admin/plan first.")

# 2. register a few fake PCs in each lab, each with an IP inside that lab's subnet
fake_pcs = []
for lab in labs:
    subnet = ipaddress.ip_network(lab["subnet"])
    pc_addresses = list(subnet.hosts())[1:]           # skip the first one, it is the gateway
    how_many = min(args.per_lab, len(pc_addresses), lab["pc_count"])

    for i in range(how_many):
        name = "SIM-" + lab["name"].replace(" ", "") + "-" + str(i + 1).zfill(2)
        try:
            pc = call_api("POST", "/api/v1/admin/pcs", {"hostname": name})
            fake_pcs.append({"name": name, "key": pc["key"], "ip": str(pc_addresses[i])})
        except Exception as e:
            print("skip", name, "(", e, ")")

# 3. send check-ins forever, each one FROM the fake PC's own IP
url = urllib.parse.urlparse(args.server)
host = url.hostname
port = url.port or 80
print(len(fake_pcs), "simulated PCs running. Ctrl+C to stop.")

while True:
    for fake in fake_pcs:
        body = json.dumps({
            "hostname": fake["name"],
            "user_logged_in": random.random() < 0.5,
            "idle_s": random.choice([5, 30, 120, 900]),
        })
        # source_address makes the TCP connection start from this IP
        conn = http.client.HTTPConnection(host, port, timeout=5, source_address=(fake["ip"], 0))
        try:
            conn.request("POST", "/api/v1/heartbeat", body,
                         {"Content-Type": "application/json", "X-PC-Key": fake["key"]})
            conn.getresponse().read()
        except Exception as e:
            print("check-in failed for", fake["name"], e)
        finally:
            conn.close()

    print(time.strftime("%H:%M:%S"), "sent", len(fake_pcs), "check-ins")
    time.sleep(args.interval)
