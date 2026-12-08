"""
Status rules and lab detection  (Aisha, tasks B3 and B4)
These are plain functions with no database, so they are easy to test and explain.
"""
import ipaddress


def compute_status(last_seen, user_logged_in, idle_s, has_active_booking, now,
                   offline_after_s, busy_idle_min):
    """
    Rules are checked in this order. The first one that matches wins.
      offline  - no check-in for offline_after_s seconds (90 s = 3 missed check-ins)
      reserved - a student has an active booking on this PC
      busy     - someone is logged in and used the PC in the last busy_idle_min minutes
      free     - anything else (online, nobody using it)
    """
    if last_seen is None:
        return "offline"                 # never checked in

    seconds_since_check_in = (now - last_seen).total_seconds()
    if seconds_since_check_in > offline_after_s:
        return "offline"

    if has_active_booking:
        return "reserved"

    if user_logged_in and idle_s < busy_idle_min * 60:
        return "busy"

    return "free"


def place_ip(ip, labs):
    """
    Find which lab a PC is in, from its IP address only.
    ip:   the address the server saw on the TCP connection, e.g. "10.13.0.70"
    labs: list of (lab_id, subnet) pairs, subnet can be None if not planned yet
    Returns the lab_id, or None if the IP fits no lab (shown to the admin as "not placed").
    """
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        return None

    for lab_id, subnet in labs:
        if subnet is None:
            continue
        if address in ipaddress.ip_network(subnet):
            return lab_id

    return None
