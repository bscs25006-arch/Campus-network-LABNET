import ipaddress
from fastapi import Request
from .config import SERVER_IP


def get_origin(client_ip: str) -> str:
    """LOCAL if loopback (the whole 127.0.0.0/8 range) or the server's own IP, else REMOTE."""
    try:
        loopback = ipaddress.ip_address(client_ip).is_loopback
    except ValueError:
        loopback = False
    return "LOCAL" if loopback or client_ip == SERVER_IP else "REMOTE"


def client_info(request: Request):
    ip = request.client.host if request.client else "unknown"
    port = request.client.port if request.client else None
    return ip, port, get_origin(ip)