"""
VLSM subnet planner  (Aisha, task B2)

Idea in short:
  - every lab needs one address per PC + 1 for the gateway (router)
  - a subnet of size 2^n loses 2 addresses: the network address and the broadcast
  - so each lab gets the smallest power-of-two block where (size - 2) >= PCs + 1
  - labs are placed biggest first, one after another, so no space is wasted

Example: campus 10.13.0.0/24, Lab A has 60 PCs
  needed = 60 + 1 = 61, smallest block with 61 usable = 64 addresses = /26
"""
import ipaddress


def parse_block(cidr):
    """Check a campus block like "10.13.0.0/24" and return it as an ip_network.
    Raises ValueError with a readable message (the route turns it into a 400)."""
    try:
        network = ipaddress.ip_network(cidr, strict=True)
    except ValueError:
        raise ValueError("Invalid network. Use a form like 10.13.0.0/24 with no host bits set")

    if network.version != 4:
        raise ValueError("Only IPv4 networks are supported")

    return network


def block_size_for(pc_count):
    """Smallest power-of-two block that fits pc_count PCs + 1 gateway."""
    needed = pc_count + 1
    size = 4                      # smallest block we use is /30 (4 addresses, 2 usable)
    while size - 2 < needed:      # -2 for network and broadcast address
        size = size * 2
    return size


def prefix_for(size):
    """A block of 2^n addresses has the prefix /(32 - n).  e.g. 64 = 2^6 -> /26"""
    host_bits = 0
    while 2 ** host_bits < size:
        host_bits = host_bits + 1
    return 32 - host_bits


def biggest_first(lab):
    """Sort key: bigger blocks first, and by name when two blocks are the same size."""
    return (-lab["size"], lab["name"])


def plan_labs(campus_cidr, labs):
    """
    campus_cidr: e.g. "10.13.0.0/24"
    labs: list of (name, pc_count) pairs
    Returns one dict per lab with its subnet, gateway, PC range and broadcast.
    Raises ValueError if the campus block is too small.
    """
    campus = parse_block(campus_cidr)

    # 1. work out the block size each lab needs
    items = []
    for name, pc_count in labs:
        items.append({
            "name": name,
            "pc_count": pc_count,
            "needed": pc_count + 1,
            "size": block_size_for(pc_count),
        })

    # 2. check that everything fits in the campus block
    total = 0
    for item in items:
        total = total + item["size"]

    if total > campus.num_addresses:
        missing = total - campus.num_addresses
        raise ValueError(f"Campus block too small: {missing} more addresses are needed")

    # 3. place labs biggest first, one after another
    items.sort(key=biggest_first)

    next_address = campus.network_address      # where the next lab starts
    result = []
    for item in items:
        prefix = prefix_for(item["size"])
        subnet = ipaddress.ip_network(f"{next_address}/{prefix}")

        result.append({
            "name": item["name"],
            "pc_count": item["pc_count"],
            "needed": item["needed"],
            "subnet": str(subnet),
            "gateway": str(subnet[1]),                 # first usable address
            "first_pc": str(subnet[2]),                # PCs get the rest
            "last_pc": str(subnet[-2]),                # last usable address
            "broadcast": str(subnet.broadcast_address),
            "usable": item["size"] - 2,
        })

        next_address = next_address + item["size"]   # jump to the start of the next block

    return result
