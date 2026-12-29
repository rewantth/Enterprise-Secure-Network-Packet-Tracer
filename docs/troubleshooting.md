# Troubleshooting

## Faults found while building the lab

| Symptom | Cause | Fix |
| --- | --- | --- |
| No DHCP on Admin, HR, IT and Finance PCs | Access switch uplinks were set as access ports | Found the real uplink ports with CDP and set them as trunks |
| DMZ servers unreachable | The VLAN 60 interface had no address | Added `ip address 192.168.60.1 255.255.255.0` to `interface vlan 60` |
| Pings to the edge router failed | 10.0.0.2 was on the wrong core port | Moved it to the port CDP showed as connected, recorded as Fa0/1 |

The captures do not agree with the third fix. They show 10.0.0.2 on Gi0/1 (down) and Fa0/1 as a trunk. They may predate the change. Run `show cdp neighbors` and `show ip interface brief` on the core switch to see where the router is connected now.

## What to check first

Work up from layer 2. ACLs are the last thing to suspect.

| Problem | Check | Usual cause |
| --- | --- | --- |
| Wrong subnet on a PC | `show vlan brief` | Access port in the wrong VLAN |
| No DHCP address | `show ip dhcp binding`, `show interfaces trunk` | VLAN missing from a trunk, or SVI down |
| SVI down | `show ip interface brief` | No active port in that VLAN |
| No routing between VLANs | `show ip route` | `ip routing` missing |
| Trunk not passing traffic | `show interfaces trunk` | VLAN not allowed, or native VLAN mismatch |
| DNS name fails but the IP works | DNS server services, client `ipconfig` | DNS service off or wrong record |
| Web server unreachable | Server services, `show access-lists` | HTTP off, wrong gateway, or an ACL |
| No OSPF neighbor | `show ip ospf neighbor` | Interface down, passive interface or area mismatch |
| SSH fails from IT | `show ip ssh` | No RSA key, or no domain name set before generating it |
| SSH works from other VLANs | `show running-config` | `access-class` missing on the VTY lines |
| Port stops passing traffic | `show port-security interface` | Too many MAC addresses learned |
| NAT table empty | `show ip nat statistics` | Inside and outside not marked, or no default route |

For a port security violation, `shutdown` then `no shutdown` on the interface restarts it. `clear port-security sticky` removes stale learned addresses on images that support it.
