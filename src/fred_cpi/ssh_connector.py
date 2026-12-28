from contextlib import contextmanager
import os

from sshtunnel import SSHTunnelForwarder

from fred_cpi import paths  # noqa: F401  (importing paths loads secrets/.env, so FRED_USE_TUNNEL is visible below)


@contextmanager
def ssh_tunnel(cfg: dict):
    """Yield the local port MySQL is reachable on; the caller connects to cfg['HOST'] on that port.

    FRED_USE_TUNNEL (read from secrets/.env or the real environment; the real environment wins):
      "1"            -> local machine: open an SSH tunnel to the droplet and yield its random local port.
                        Keep the `with` open for as long as the DB connection is in use.
      anything else  -> droplet: MySQL is local, so there is no tunnel; yield cfg['PORT'] (3306 in secrets.yaml).

    Both branches yield the same thing, a port number, so callers never need to know which one ran.
    Called by: main.main (once per run).
    """
    if os.environ.get("FRED_USE_TUNNEL", "0") == "1":
        with SSHTunnelForwarder(
            ssh_address_or_host=(cfg['VM_URL'], 22),
            ssh_username=cfg['VM_USER'],
            ssh_password=cfg['VM_PASSWORD'],
            remote_bind_address=("localhost", 3306),  # MySQL as seen from the droplet
            local_bind_address=("127.0.0.1", 0),      # port 0 = let the OS pick a free local port
        ) as tunnel:
            print(f"Tunnel active. Local port: {tunnel.local_bind_port}")
            yield tunnel.local_bind_port
    else:
        yield int(cfg['PORT'])
