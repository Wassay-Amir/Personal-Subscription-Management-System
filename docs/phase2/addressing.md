# Phase 2 addressing (XX = 26)

| Hostname | Lab IP / mask | Gateway | MAC (host-only adapter) | Interface | Role |
|---|---|---|---|---|---|
| bsai25026-web | 192.168.26.10/24 | none (on-link) | 08:00:27:f3:2d:be | enp0s8 | VM1: Nginx + frontend |
| bsai25026-api | 192.168.26.20/24 | none (on-link) | 08:00:27:ae:20:66 | enp0s8 | VM2: backend + PostgreSQL |
| laptop (host-only adapter) | 192.168.26.1/24 | - | 0a:00:27:00:00:0f | VirtualBox Host-Only | browser / curl |

Network 192.168.26.0, broadcast 192.168.26.255, 254 usable hosts (.1 - .254).
Default route of each VM: via the NAT adapter (10.0.2.2 on enp0s3), used only for apt / git.
