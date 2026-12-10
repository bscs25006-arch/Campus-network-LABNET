# VM1 setup (bscs25006-web): Nginx + frontend

VM1 serves the Vue build on port 80 and forwards every `/api/` request to VM2 (`api.lab.local:8000`).
Lab network: 192.168.6.0/24 (host laptop = .1, VM1 = .10, VM2 = .20).

## 1. Host-only network (VirtualBox, on the laptop running the VM)

File → Tools → Network Manager → Host-only Networks → Create:

- IPv4 address `192.168.6.1`, mask `255.255.255.0`
- DHCP server: **off**

## 2. Create the VM

- Ubuntu Server 24.04, 1 GB RAM, 1 CPU, 10 GB disk, no desktop
- Adapter 1: **NAT** (internet, only for `apt`)
- Adapter 2: **Host-only Adapter** → the 192.168.6.x network from step 1
- During install: hostname `bscs25006-web`, tick **Install OpenSSH server**

## 3. Packages and project files

```bash
sudo apt update
sudo apt install -y nginx git
git clone https://github.com/bscs25006-arch/Campus-network-LABNET.git ~/labnet
hostname        # must print bscs25006-web (else: sudo hostnamectl set-hostname bscs25006-web)
```

## 4. Static IP (no gateway)

```bash
ip link                                   # find the host-only adapter (usually enp0s8)
sudo cp ~/labnet/deploy/vm1/60-lab.yaml /etc/netplan/
sudo chmod 600 /etc/netplan/60-lab.yaml
sudo netplan apply
ip addr show enp0s8                       # shows 192.168.6.10/24
ip route                                  # 192.168.6.0/24 dev enp0s8 ... scope link; default via the NAT adapter
ping -c 3 192.168.6.1                     # the host laptop answers
```

## 5. Name for VM2

```bash
echo "192.168.6.20    api.lab.local" | sudo tee -a /etc/hosts
getent hosts api.lab.local                # 192.168.6.20 api.lab.local
```

## 6. Nginx site

```bash
sudo cp ~/labnet/deploy/vm1/lab /etc/nginx/sites-available/lab
sudo ln -s /etc/nginx/sites-available/lab /etc/nginx/sites-enabled/lab
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t                             # syntax is ok / test is successful
sudo systemctl enable --now nginx
sudo systemctl reload nginx
```

## 7. Frontend build

On the laptop (WSL Ubuntu), from the repo:

```bash
cd frontend
npm install
npm run build                             # creates frontend/dist
scp -r dist <vm-user>@192.168.6.10:~/
```

If `scp` from WSL cannot reach 192.168.6.10, run the same `scp` command from Windows PowerShell in the
`frontend` folder.

On VM1:

```bash
sudo rm -rf /var/www/app
sudo mkdir -p /var/www/app
sudo cp -r ~/dist/* /var/www/app/
```

## 8. Check

- Browser on the laptop: `http://192.168.6.10` shows LabNet; refreshing `http://192.168.6.10/labs` still works.
- Until VM2 is running, pages that call the API show "Request failed (502)". That is Nginx reporting that
  `api.lab.local:8000` does not answer yet, and goes away once VM2 is up.

## 9. Evidence (hostname visible in every screenshot)

```bash
ip link                    # MAC of enp0s8 for the addressing table
ip addr
ip route
ip neigh                   # after pinging VM2 / the laptop
cat /etc/hosts
ping -c 3 api.lab.local    # once VM2 is up
sudo ss -tulnp             # nginx listening on 0.0.0.0:80
```
