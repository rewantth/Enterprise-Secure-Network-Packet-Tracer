# Addressing

## Subnets

| Network | Subnet | Gateway | Method | Purpose |
| --- | --- | --- | --- | --- |
| VLAN 10 ADMIN | 192.168.10.0/24 | 192.168.10.1 | DHCP | Admin users |
| VLAN 20 HR | 192.168.20.0/24 | 192.168.20.1 | DHCP | HR users |
| VLAN 30 IT | 192.168.30.0/24 | 192.168.30.1 | DHCP | IT users, and the source for device management |
| VLAN 40 FINANCE | 192.168.40.0/24 | 192.168.40.1 | DHCP | Finance users |
| VLAN 50 GUEST | 192.168.50.0/24 | 192.168.50.1 | DHCP | Guest devices |
| VLAN 60 DMZ_SERVERS | 192.168.60.0/24 | 192.168.60.1 | Static | DNS, web and AAA servers |
| VLAN 99 MANAGEMENT | 192.168.99.0/24 | 192.168.99.1 | Static | Switch management |
| VLAN 999 BLACK_HOLE_UNUSED | none | none | none | Unused ports, and native VLAN in the reference design |
| Core to edge link | 10.0.0.0/30 | not applicable | Static | Routed point-to-point link |
| ISP link (reference design only) | 203.0.113.0/30 | 203.0.113.1 | Static | Simulated internet |

## Device addresses

| Device | Interface | Address | Mask |
| --- | --- | --- | --- |
| EDGE-R1 | Gi0/0 | 10.0.0.1 | 255.255.255.252 |
| CORE-SW1 | Routed uplink | 10.0.0.2 | 255.255.255.252 |
| CORE-SW1 | Vlan10, 20, 30, 40, 50, 60 | 192.168.x.1 | 255.255.255.0 |
| DNS-SERVER | Fa0 | 192.168.60.10 | 255.255.255.0 |
| WEB-SERVER | Fa0 | 192.168.60.20 | 255.255.255.0 |
| AAA-SERVER | Fa0 | 192.168.60.30 | 255.255.255.0 |

The next addresses come from the reference configs, and no capture shows them.

| Device | Interface | Address |
| --- | --- | --- |
| Core-SW | Vlan99 | 192.168.99.1/24 |
| Admin-SW | Vlan99 | 192.168.99.11/24 |
| HR-SW | Vlan99 | 192.168.99.12/24 |
| IT-SW | Vlan99 | 192.168.99.13/24 |
| Finance-SW | Vlan99 | 192.168.99.14/24 |
| DMZ-Server-SW | Vlan99 | 192.168.99.15/24 |
| Edge-Router | Loopback99 | 192.168.99.254/32 |
| Edge-Router | Gi0/1 | 203.0.113.2/30 |
| Guest access point | LAN | 192.168.50.2/24 |

The edge router is not in VLAN 99. The loopback borrows an address from the management range so that the router has a stable target for SSH.

## DHCP scopes

The core switch serves DHCP. The pool settings below are from [core-switch.txt](../configs/core-switch.txt), and the leases are from the [binding capture](../evidence/screenshots/05-core-show-ip-dhcp-binding.png).

| Pool | Network | Excluded | Default router | DNS server | Domain | Leases seen |
| --- | --- | --- | --- | --- | --- | --- |
| ADMIN | 192.168.10.0/24 | .1 to .20 | 192.168.10.1 | 192.168.60.10 | securewave.local | .21, .22 |
| HR | 192.168.20.0/24 | .1 to .20 | 192.168.20.1 | 192.168.60.10 | securewave.local | .21, .22 |
| IT | 192.168.30.0/24 | .1 to .20 | 192.168.30.1 | 192.168.60.10 | securewave.local | .21, .22 |
| FINANCE | 192.168.40.0/24 | .1 to .20 | 192.168.40.1 | 192.168.60.10 | securewave.local | .21, .22 |
| GUEST | 192.168.50.0/24 | .1 to .20 | 192.168.50.1 | 192.168.60.10 | securewave.local | .21 |

Which PC gets which address depends on the order the PCs ask. Run `ipconfig` on a PC before using its address in a test.

## DNS records

| Type | Name | Address |
| --- | --- | --- |
| A | `www.securewave.local` | 192.168.60.20 |
| A | `dns.securewave.local` | 192.168.60.10 |
| A (optional) | `aaa.securewave.local` | 192.168.60.30 |
