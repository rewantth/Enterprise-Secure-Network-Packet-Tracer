# SecureWave enterprise network

A Cisco Packet Tracer lab of a branch office: eight VLANs, routing on a multilayer core switch, DHCP, and a DMZ segment with DNS, web and AAA servers. It is a simulation, and any credentials in it are for the lab only.

[Download the .pkt file](SecureWave_Working_Base_Final.pkt) or [read the documentation on GitHub](https://github.com/rewantth/Enterprise-Secure-Network-Packet-Tracer#readme).

## Topology

![Packet Tracer topology](https://raw.githubusercontent.com/rewantth/Enterprise-Secure-Network-Packet-Tracer/main/evidence/screenshots/01-full-topology.png)

## VLANs on the core switch

![show vlan brief](https://raw.githubusercontent.com/rewantth/Enterprise-Secure-Network-Packet-Tracer/main/evidence/screenshots/02-core-show-vlan-brief.png)

## Trunks

![show interfaces trunk](https://raw.githubusercontent.com/rewantth/Enterprise-Secure-Network-Packet-Tracer/main/evidence/screenshots/03-core-show-interfaces-trunk.png)

## Interfaces

![show ip interface brief](https://raw.githubusercontent.com/rewantth/Enterprise-Secure-Network-Packet-Tracer/main/evidence/screenshots/04-core-show-ip-interface-brief.png)

## DHCP leases

![show ip dhcp binding](https://raw.githubusercontent.com/rewantth/Enterprise-Secure-Network-Packet-Tracer/main/evidence/screenshots/05-core-show-ip-dhcp-binding.png)

## Web server by name

![Browser showing www.securewave.local](https://raw.githubusercontent.com/rewantth/Enterprise-Secure-Network-Packet-Tracer/main/evidence/screenshots/10-web-by-dns-name.png)

## Not yet shown

ACLs, port security, OSPF and SSH restrictions are written up as a reference design. No capture shows them running in the lab. The [evidence notes](https://github.com/rewantth/Enterprise-Secure-Network-Packet-Tracer/blob/main/evidence/README.md) list what is missing.
