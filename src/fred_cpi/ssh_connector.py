from sshtunnel import SSHTunnelForwarder
from pathlib import Path
from contextlib import contextmanager
import platform
import os


@contextmanager
def ssh_tunnel(cfg:dict):
    #this function should only yield a tunnel if run from my local machine, and not from the droplet; if run from droplet, just return the port
    """Yield the local port MySQL is reachable on. """
    with SSHTunnelForwarder(
        ssh_address_or_host=(cfg['VM_URL'],22),
        ssh_username=cfg['VM_USER'],
        ssh_password=cfg['VM_PASSWORD'],
        # target server host, port
        # local host, port
        remote_bind_address=("localhost", 3306),  # Forward to remote MySQL
        local_bind_address=("127.0.0.1", 0),  # Listen on all local interfaces
        ) as tunnel:
        print(f"Tunnel active. Local port: {tunnel.local_bind_port}")
                # Keep the tunnel open
        yield tunnel
    