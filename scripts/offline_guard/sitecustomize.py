"""Optional Python audit guard for offline CLI verification, inherited via PYTHONPATH.

This guards Python network APIs in the wrapper/validator processes. The Rust
binary has no network code; this is not an operating-system firewall.
"""
import sys

def deny_network(event,args):
    if event in {'socket.connect','socket.connect_ex','socket.getaddrinfo','urllib.Request'}:
        raise RuntimeError('Offline verification forbids Python network access: '+event)

sys.addaudithook(deny_network)
