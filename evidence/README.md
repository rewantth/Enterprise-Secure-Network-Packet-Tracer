# Evidence

The lab is [SecureWave_Working_Base_Final.pkt](SecureWave_Working_Base_Final.pkt). The screenshots below were taken from it at some point during the build, and may not all reflect the saved file.

## Captured

| File | Shows | Worth noting |
| --- | --- | --- |
| [01-full-topology.png](screenshots/01-full-topology.png) | All devices and links, lights green | Guest laptop is wired to the admin switch |
| [02-core-show-vlan-brief.png](screenshots/02-core-show-vlan-brief.png) | VLANs 10 to 999 exist on the core | Fa0/2, Fa0/8 to Fa0/24 and Gi0/2 are in VLAN 1 |
| [03-core-show-interfaces-trunk.png](screenshots/03-core-show-interfaces-trunk.png) | Six trunks up | Native VLAN is 1, and most trunks allow all eight VLANs |
| [04-core-show-ip-interface-brief.png](screenshots/04-core-show-ip-interface-brief.png) | Vlan10 to Vlan60 up with their .1 addresses | Gi0/1 (10.0.0.2) is down, and Vlan99 is below the crop |
| [05-core-show-ip-dhcp-binding.png](screenshots/05-core-show-ip-dhcp-binding.png) | Nine leases across VLANs 10 to 50 | All start at .21 or higher |
| [06-ipconfig-vlan10.png](screenshots/06-ipconfig-vlan10.png) | 192.168.10.21, gateway 192.168.10.1 | |
| [07-ipconfig-vlan20.png](screenshots/07-ipconfig-vlan20.png) | 192.168.20.21, gateway 192.168.20.1 | |
| [08-ipconfig-vlan30.png](screenshots/08-ipconfig-vlan30.png) | 192.168.30.21, gateway 192.168.30.1 | |
| [09-ipconfig-vlan40.png](screenshots/09-ipconfig-vlan40.png) | 192.168.40.21, gateway 192.168.40.1 | |
| [10-web-by-dns-name.png](screenshots/10-web-by-dns-name.png) | `http://www.securewave.local` loads | The client that loaded it is not shown |

## Still to capture

No screenshot shows a ping. These would close the gaps, in roughly this order. Use the commands and expected results in [verification](../docs/verification.md).

| Capture | Suggested file name |
| --- | --- |
| Ping between two VLANs | `11-inter-vlan-ping.png` |
| `tracert` from a PC to the web server | `12-tracert-to-web.png` |
| `show ip interface brief` with the edge link up, and a ping to 10.0.0.1 | `13-edge-link.png` |
| `show ip ospf neighbor` | `14-ospf-neighbor.png` |
| `show access-lists` after blocked and allowed tests | `15-acl-counters.png` |
| HR to Finance ping failing | `16-hr-to-finance-blocked.png` |
| Guest to an internal host failing, and guest web access working | `17-guest-policy.png` |
| DMZ server ping to a user PC failing | `18-dmz-to-internal-blocked.png` |
| SSH working from IT and failing from HR | `19-ssh-policy.png` |
| `show port-security` on an access switch | `20-port-security.png` |

Show the device name, the command and the output in the same image. Mark a control as working in the main [README](../README.md) only after its capture is here.
