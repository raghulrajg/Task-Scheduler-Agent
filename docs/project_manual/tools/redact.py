"""Remove device addresses from text that the manual's generators copy out of the repositories.

The manual never shows a site, controller, camera, PLC or broker address. Docstrings,
signatures and program output sometimes contain one, so every generator passes its
text through redact() before writing it.

Kept: loopback, the unspecified address, netmasks, the link-local and private network
ranges written as networks (x.x.0.0), and the RFC 5737 documentation addresses.
"""
from __future__ import annotations

import ipaddress
import re

PLACEHOLDER = "x.x.x.x"  # no angle brackets: Markdown would read <address> as an HTML tag
IPV4 = re.compile(r"(?<![\w.])(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})(?![\w.]*\d)")
IP_COMMA = re.compile(r"IPAddress(\s*\w*\s*)\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\s*\)")
ALLOWED = {"127.0.0.1", "0.0.0.0", "255.255.255.255", "255.255.255.0", "255.255.0.0", "255.0.0.0",
           "169.254.0.0", "10.0.0.0", "172.16.0.0", "192.168.0.0"}
DOC_NETS = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]


def allowed(addr: str) -> bool:
    if addr in ALLOWED:
        return True
    try:
        ip = ipaddress.ip_address(addr)
    except ValueError:
        return True  # not an address (for example a version number with an octet above 255)
    return any(ip in n for n in DOC_NETS)


def addresses(text: str) -> list[str]:
    """Every IPv4 address in the text that redact() would remove, dotted and IPAddress(a, b, c, d) forms."""
    out = [".".join(m.groups()) for m in IPV4.finditer(text)]
    out += [".".join(re.findall(r"\d{1,3}", m.group(0).split("(", 1)[1])) for m in IP_COMMA.finditer(text)]
    return [a for a in out if not allowed(a)]


def redact(text: str, placeholder: str = PLACEHOLDER) -> str:
    text = IPV4.sub(lambda m: m.group(0) if allowed(".".join(m.groups())) else placeholder, text)
    return IP_COMMA.sub(lambda m: f"IPAddress{m.group(1)}({placeholder})", text)
