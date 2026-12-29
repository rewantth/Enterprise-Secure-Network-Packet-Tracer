# Security controls

VLANs and DHCP are visible in the lab captures. The ACLs, port security, SSH restrictions and AAA settings on this page come from the reference configs, and no capture shows them running. VLANs alone do not block anything here, because the core switch routes between all of them.

## Segmentation

| Zone | VLAN | Trust | Intent |
| --- | --- | --- | --- |
| Admin | 10 | Business sensitive | Reach departments and the DMZ, no device management |
| HR | 20 | Sensitive data | Reach approved DMZ services only |
| IT | 30 | Administrative | Reach everything, and the only source for SSH |
| Finance | 40 | Highly sensitive | Reachable from Admin and IT, reaches DMZ services |
| Guest | 50 | Untrusted | DNS and HTTP in the DMZ, nothing internal |
| DMZ | 60 | Semi-trusted | Answer requests, never start them |
| Management | 99 | Restricted | Device management only |
| Unused | 999 | None | Parking VLAN with no gateway |

## DMZ

The DNS, web and AAA servers sit in VLAN 60, apart from every user VLAN. `DMZ_IN` lets them send DNS, HTTP, AAA and ping replies to internal addresses and drops anything else they send inward, so a compromised server cannot open connections into a department.

This is filtering on a switch SVI. There is no firewall, and IOS ACLs keep no session state. A packet that looks like a reply (for example, sourced from port 80 on the web server) passes whether or not anyone asked for it.

## ACLs

All are applied inbound on the source VLAN's gateway, so unwanted traffic is dropped before it is routed.

| ACL | Applied to | Permits | Denies |
| --- | --- | --- | --- |
| `ADMIN_IN` | Vlan10 | DHCP, then everything except management | 192.168.99.0/24 |
| `HR_IN` | Vlan20 | DHCP, replies to Admin and IT, DNS, HTTP and ping to the DMZ | All other 192.168.0.0/16 |
| `IT_IN` | Vlan30 | DHCP and everything from VLAN 30 | Nothing |
| `FINANCE_IN` | Vlan40 | DHCP, replies to Admin and IT, DNS, HTTP and ping to the DMZ | All other 192.168.0.0/16 |
| `GUEST_IN` | Vlan50 | DHCP, DNS and HTTP to the DMZ | All other 192.168.0.0/16, and 10.0.0.0/8 |
| `DMZ_IN` | Vlan60 | Service and ping replies | All other 192.168.0.0/16 |
| `MGMT_IN` | Vlan99 | SSH and ping replies to IT | All other 192.168.0.0/16 |
| `SSH_IT_ONLY` | VTY lines | 192.168.30.0/24 | Everything else |

Each extended ACL ends by permitting its own subnet to anywhere else, which leaves room for the simulated internet. The [full rules](../configs/core-switch.txt) are in the core switch file.

## Layer 2

Access ports use port security with sticky MAC learning and violation mode `restrict`, plus PortFast and BPDU guard. Unused ports are shut down and placed in VLAN 999, and trunks use 999 as the native VLAN. The lab captures show native VLAN 1 and unused core ports in VLAN 1, so this part still needs to be applied there.

## Management plane

SSH version 2 only, local accounts with hashed secrets, an enable secret, a console password, a login banner, and `SSH_IT_ONLY` on every VTY line. AAA uses the local user database. A RADIUS or TACACS+ setup against the AAA server is left commented out in the router file.

## Known problems in the reference ACLs

These come from reading the rules. The [tests](../tests/test_netgen.py) check the ping behaviour against a small model of the ACLs, but nothing here has been tried in Packet Tracer, so the rules in [network.yaml](../network.yaml) are unchanged. To apply a fix, add the line there and run `python tools/netgen.py`.

### Users cannot ping their own gateway

`HR_IN`, `FINANCE_IN`, `GUEST_IN`, `DMZ_IN` and `MGMT_IN` deny traffic to 192.168.0.0/16, and that range includes the gateway address. DHCP still works, and so does routed traffic the ACL permits. Only traffic addressed to the gateway itself is affected, which makes basic troubleshooting confusing. A line like this, placed above the deny rules, would fix it for guests:

```text
permit icmp 192.168.50.0 0.0.0.255 host 192.168.50.1 echo
```

### IT cannot ping guest devices

The design intends IT to troubleshoot guest devices. `IT_IN` lets the request out, but `GUEST_IN` drops the reply. To allow it, add this above the deny rules in `GUEST_IN`:

```text
permit icmp 192.168.50.0 0.0.0.255 192.168.30.0 0.0.0.255 echo-reply
```

### External AAA would fail for most switches

`MGMT_IN` has no rule for traffic from the access switches to the AAA server, so their requests would be dropped. The commented RADIUS example also uses port 1645, while `DMZ_IN` lets AAA replies out on 1812 and 1813. Both need attention before turning external AAA on. Local login is not affected.

### Gigabit ports on the access switches stay enabled

The access switch configs shut down unused FastEthernet ports only. Gi0/1 and Gi0/2 on each 2960 are left enabled in VLAN 1. Shut them down by hand until the generator covers them.

### Admin can send to guests

`ADMIN_IN` does not deny VLAN 50. Admin packets reach guest devices, though replies are dropped by `GUEST_IN`. Add a deny for 192.168.50.0/24 if Admin should not reach guests at all.
