# Topology

## The lab as built

This diagram follows the [topology screenshot](../evidence/screenshots/01-full-topology.png). Device names are the labels in the Packet Tracer workspace.

```mermaid
graph TD
    EDGE["EDGE-R1<br/>2911 router"] --- CORE["CORE-SW1<br/>3560-24PS multilayer switch"]

    CORE --- ASW["ADMIN-SW1<br/>2960-24TT"]
    CORE --- HSW["HR-SW1<br/>2960-24TT"]
    CORE --- ISW["IT-SW1<br/>2960-24TT"]
    CORE --- FSW["FINANCE-SW1<br/>2960-24TT"]
    CORE --- DSW["DMZ-SW1<br/>2960-24TT"]

    ASW --- A1["ADMIN-PC1"]
    ASW --- A2["ADMIN-PC2"]
    ASW --- G1["GUEST-LAPTOP1<br/>wired"]
    HSW --- H1["HR-PC1"]
    HSW --- H2["HR-PC2"]
    ISW --- I1["IT-PC1"]
    ISW --- I2["IT-PC2"]
    FSW --- F1["FINANCE-PC1"]
    FSW --- F2["FINANCE-PC2"]
    DSW --- DNS["DNS-SERVER<br/>192.168.60.10"]
    DSW --- WEB["WEB-SERVER<br/>192.168.60.20"]
    DSW --- AAA["AAA-SERVER<br/>192.168.60.30"]
```

The core switch is the default gateway for every VLAN. Traffic between two VLANs goes up to the core and back down without reaching the edge router.

The guest laptop is cabled to the admin access switch. No wireless access point or ISP router appears in the screenshot.

## Differences in the reference design

The files in [configs/](../configs/README.md) describe a slightly different network.

| Area | Lab | Reference design |
| --- | --- | --- |
| Guest access | Laptop wired to ADMIN-SW1 | Wireless access point on the DMZ switch, port Fa0/3 |
| ISP | None shown | Optional ISP router on EDGE-R1 Gi0/1, with NAT |
| Core trunk ports | Fa0/1 and Fa0/3 to Fa0/7 | Fa0/1 to Fa0/5 |
| Native VLAN on trunks | 1 | 999 |
| Allowed VLANs on trunks | All eight on most trunks | Only the VLANs each switch needs |
| Core to edge | 10.0.0.2 on Gi0/1 in the capture | Gi0/1 |

The device names differ too.

| Lab label | Hostname in configs |
| --- | --- |
| EDGE-R1 | Edge-Router |
| CORE-SW1 | Core-SW |
| ADMIN-SW1 | Admin-SW |
| HR-SW1 | HR-SW |
| IT-SW1 | IT-SW |
| FINANCE-SW1 | Finance-SW |
| DMZ-SW1 | DMZ-Server-SW |

## Ports in the reference design

| Device | Port | Connects to | Mode | VLANs |
| --- | --- | --- | --- | --- |
| Edge-Router | Gi0/0 | Core-SW Gi0/1 | Routed | 10.0.0.0/30 |
| Edge-Router | Gi0/1 | ISP router (optional) | Routed | 203.0.113.0/30 |
| Core-SW | Fa0/1 | Admin-SW Fa0/24 | Trunk | 10, 99, 999 |
| Core-SW | Fa0/2 | HR-SW Fa0/24 | Trunk | 20, 99, 999 |
| Core-SW | Fa0/3 | IT-SW Fa0/24 | Trunk | 30, 99, 999 |
| Core-SW | Fa0/4 | Finance-SW Fa0/24 | Trunk | 40, 99, 999 |
| Core-SW | Fa0/5 | DMZ-Server-SW Fa0/24 | Trunk | 50, 60, 99, 999 |
| Admin, HR, IT and Finance switches | Fa0/1, Fa0/2 | The two department PCs | Access | 10, 20, 30, 40 |
| DMZ-Server-SW | Fa0/1 | DNS server | Access | 60 |
| DMZ-Server-SW | Fa0/2 | Web server | Access | 60 |
| DMZ-Server-SW | Fa0/3 | Guest access point | Access | 50 |
| DMZ-Server-SW | Fa0/4 | AAA server | Access | 60 |

Use straight-through cables for PCs, servers and the router, and crossover cables (or auto-MDIX) between switches.
