# Verification

These are expected results, worked out from the addressing and the ACL rules. For what has been captured from the lab, see [evidence](../evidence/README.md).

Get each PC's address with `ipconfig` first. Packet Tracer PCs use `ping` and `tracert`. The first ping to a new destination often loses a packet or two while ARP resolves, so run it twice.

## Before ACLs are applied

| From | Test | Expected |
| --- | --- | --- |
| Any PC | `ipconfig` | Address .21 or higher in its own subnet, gateway .1, DNS 192.168.60.10 |
| ADMIN-PC1 | `ping` ADMIN-PC2 | Replies, without using the gateway |
| Any PC | `ping` its gateway | Replies |
| ADMIN-PC1 | `ping 192.168.60.10` | Replies |
| HR-PC1 | `ping` FINANCE-PC1 | Replies, since nothing filters yet |
| Any PC | Browse to `http://www.securewave.local` | Web server page |

## Traceroute

The core switch is the only routed hop between VLANs.

| From | Command | Expected hops |
| --- | --- | --- |
| ADMIN-PC1 | `tracert 192.168.60.20` | 192.168.10.1, then 192.168.60.20 |
| IT-PC1 | `tracert` FINANCE-PC1 | 192.168.30.1, then FINANCE-PC1 |
| ADMIN-PC1 | `tracert` ADMIN-PC2 | ADMIN-PC2 only |
| ADMIN-PC1 | `tracert 10.0.0.1` | 192.168.10.1, then 10.0.0.1 |

The last test needs the routed link up and a route on the edge back to VLAN 10 (OSPF in the reference design).

## With the reference ACLs

Ping from the row to the column. "Yes" means replies come back. The [tests](../tests/test_netgen.py) check this table against the rules in `network.yaml`, so update both together.

| From \ To | Admin | HR | IT | Finance | Guest | DMZ | Switch management |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Admin | same VLAN | yes | yes | yes | no | yes | no |
| HR | no | same VLAN | no | no | no | yes | no |
| IT | yes | yes | same VLAN | yes | no | yes | yes |
| Finance | no | no | no | same VLAN | no | yes | no |
| Guest | no | no | no | no | same VLAN | no | no |
| DMZ | no | no | no | no | no | same VLAN | no |

Guest devices cannot ping the DMZ, yet DNS and web browsing work, because `GUEST_IN` permits only those two services. See [known problems](security-controls.md#known-problems-in-the-reference-acls) for gateway pings and IT to Guest.

Where the table says no, `tracert` should not reach the destination either. After running blocked tests, `show access-lists` on the core switch should show the deny counters rising.

## Services, SSH and port security

| From | Test | Expected with the reference configs |
| --- | --- | --- |
| Guest device | Browse to `http://192.168.60.20` | Page loads |
| Guest device | Browse to `http://www.securewave.local` | Page loads |
| IT-PC1 | `ssh -l netadmin 192.168.99.1` | Login prompt |
| IT-PC1 | `ssh -l netadmin 192.168.99.254` | Login prompt on the edge router |
| HR-PC1 or ADMIN-PC1 | `ssh -l netadmin 192.168.99.1` | Refused or timed out |
| Extra device on a secured port | Send traffic after the MAC limit is used | `show port-security interface` counts violations |

## Show commands

| Command | Where | Look for |
| --- | --- | --- |
| `show vlan brief` | All switches | VLANs present, ports where expected |
| `show interfaces trunk` | All switches | Trunks up, native and allowed VLANs as designed |
| `show ip interface brief` | Core, router | SVIs and routed link up |
| `show ip route` | Core, router | Connected subnets and OSPF routes |
| `show ip ospf neighbor` | Core, router | One neighbor in full state |
| `show ip dhcp binding` | Core | One lease per client |
| `show access-lists` | Core | Match counters rising during tests |
| `show ip ssh` | All devices | Version 2 |
| `show port-security` | Access switches | Secure ports listed |
