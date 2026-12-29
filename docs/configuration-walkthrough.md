# Configuration walkthrough

This walks through the reference design one device at a time, in an order that lets you test each step. The full files are in [configs/](../configs/README.md), generated from [network.yaml](../network.yaml). Build in a new Packet Tracer workspace, or remap the ports first, because the saved lab is cabled differently.

Passwords appear here as `<placeholders>`.

## 1. Core switch: VLANs and routing

Create the VLANs and turn the 3560 into a router.

```text
ip routing

vlan 10
 name ADMIN
vlan 20
 name HR
vlan 30
 name IT
vlan 40
 name FINANCE
vlan 50
 name GUEST
vlan 60
 name DMZ_SERVERS
vlan 99
 name MANAGEMENT
vlan 999
 name BLACK_HOLE_UNUSED
```

Check with `show vlan brief`.

## 2. Core switch: trunks

Each trunk carries only what its access switch needs. The 3560 needs the encapsulation set before it accepts trunk mode.

```text
interface FastEthernet0/1
 description Trunk to Admin-SW Fa0/24
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99,999
```

Repeat for Fa0/2 to Fa0/5 with the VLAN lists in the [port table](topology.md#ports-in-the-reference-design). Set the same native VLAN on both ends of a trunk. Check with `show interfaces trunk`.

## 3. Core switch: gateways

One switched virtual interface per VLAN. VLAN 999 gets none.

```text
interface Vlan10
 description ADMIN default gateway
 ip address 192.168.10.1 255.255.255.0
 no shutdown
```

The reference file also applies the ACLs here. Leave them off until steps 1 to 9 work, then add them. An SVI stays down until some port in its VLAN is up, so finish the access switches before reading too much into `show ip interface brief`.

## 4. Core switch: DHCP

```text
ip dhcp excluded-address 192.168.10.1 192.168.10.20

ip dhcp pool ADMIN
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
 dns-server 192.168.60.10
 domain-name securewave.local
```

Repeat for HR, IT, FINANCE and GUEST using the [scope table](addressing.md#dhcp-scopes). Check with `show ip dhcp binding` after the PCs are set to DHCP.

## 5. Department access switches

Admin, HR, IT and Finance switches share one template.

| Switch | Department VLAN | Management address | Core port |
| --- | --- | --- | --- |
| Admin-SW | 10 | 192.168.99.11 | Fa0/1 |
| HR-SW | 20 | 192.168.99.12 | Fa0/2 |
| IT-SW | 30 | 192.168.99.13 | Fa0/3 |
| Finance-SW | 40 | 192.168.99.14 | Fa0/4 |

For Admin-SW:

```text
vlan 10
 name ADMIN
vlan 99
 name MANAGEMENT
vlan 999
 name BLACK_HOLE_UNUSED

interface range FastEthernet0/1 - 2
 switchport mode access
 switchport access vlan 10
 switchport port-security
 switchport port-security maximum 2
 switchport port-security mac-address sticky
 switchport port-security violation restrict
 spanning-tree portfast
 spanning-tree bpduguard enable

interface FastEthernet0/24
 description Trunk to Core-SW Fa0/1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99,999

interface range FastEthernet0/3 - 23
 switchport mode access
 switchport access vlan 999
 shutdown

interface Vlan99
 ip address 192.168.99.11 255.255.255.0
 no shutdown

ip default-gateway 192.168.99.1
```

Check with `show vlan brief`, `show port-security` and `show interfaces status`.

## 6. DMZ switch

The servers allow one MAC address each. The guest access point port allows ten, since several wireless clients can appear behind it.

```text
interface FastEthernet0/1
 description DNS-Server in DMZ VLAN
 switchport mode access
 switchport access vlan 60
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation restrict

interface FastEthernet0/3
 description Guest AP LAN port in VLAN 50
 switchport mode access
 switchport access vlan 50
 switchport port-security
 switchport port-security maximum 10
```

Fa0/2 (web) and Fa0/4 (AAA) match Fa0/1. The trunk on Fa0/24 allows VLANs 50, 60, 99 and 999, Fa0/5 to Fa0/23 are shut down in VLAN 999, and the management address is 192.168.99.15.

## 7. Edge router

The router links to the core, optionally translates addresses toward a simulated ISP, and shares routes with the core over OSPF.

```text
interface GigabitEthernet0/0
 description Routed link to Core-SW Gi0/1
 ip address 10.0.0.1 255.255.255.252
 ip nat inside
 no shutdown

ip access-list standard NAT_INSIDE
 permit 192.168.0.0 0.0.255.255
ip nat inside source list NAT_INSIDE interface GigabitEthernet0/1 overload
ip route 0.0.0.0 0.0.0.0 203.0.113.1
```

On the core switch, the other end of the link is a routed port:

```text
interface GigabitEthernet0/1
 no switchport
 ip address 10.0.0.2 255.255.255.252
 no shutdown
```

## 8. OSPF

Without this (or static routes) the router has no route back to the VLANs.

```text
! Core-SW
router ospf 10
 router-id 2.2.2.2
 passive-interface default
 no passive-interface GigabitEthernet0/1
 network 10.0.0.0 0.0.0.3 area 0
 network 192.168.10.0 0.0.0.255 area 0

! Edge-Router
router ospf 10
 router-id 1.1.1.1
 passive-interface default
 no passive-interface GigabitEthernet0/0
 network 10.0.0.0 0.0.0.3 area 0
 network 192.168.99.254 0.0.0.0 area 0
 default-information originate
```

The core file has one `network` line per VLAN. The router only advertises the default route while it has one, which here means the ISP link is up. Check with `show ip ospf neighbor` and `show ip route`.

## 9. Servers and clients

For each server, set the static address, mask 255.255.255.0 and gateway 192.168.60.1 under Desktop > IP Configuration.

| Server | Service to enable | Notes |
| --- | --- | --- |
| DNS-SERVER | Services > DNS | Add the [A records](addressing.md#dns-records) |
| WEB-SERVER | Services > HTTP | The default Packet Tracer page is enough for the test |
| AAA-SERVER | Services > AAA | Optional. Device support varies by Packet Tracer version |

Set every PC and laptop to DHCP. The wireless guest setup is in [guest-wireless.md](../configs/guest-wireless.md).

## 10. Management hardening

This goes on the router and all six switches.

```text
service password-encryption
enable secret <enable-secret>
username netadmin privilege 15 secret <admin-secret>
banner motd # UNAUTHORIZED ACCESS TO SECUREWAVE SOLUTIONS NETWORK DEVICES IS PROHIBITED. ACCESS IS MONITORED. #

aaa new-model
aaa authentication login default local
aaa authorization exec default local

ip domain-name securewave.local
crypto key generate rsa modulus 1024
ip ssh version 2

ip access-list standard SSH_IT_ONLY
 permit 192.168.30.0 0.0.0.255
 deny any

line console 0
 password <console-password>
 login
line vty 0 4
 access-class SSH_IT_ONLY in
 login authentication default
 transport input ssh
```

The files repeat the VTY block for lines 5 to 15. If a device rejects `login authentication default`, use `login local`. The 1024-bit key is what the lab uses. Use at least 2048 bits on real hardware.

## 11. ACLs

Apply the named ACLs from [core-switch.txt](../configs/core-switch.txt) inbound on each SVI, one at a time, testing as you go. Read [security controls](security-controls.md#known-problems-in-the-reference-acls) first.

```text
interface Vlan50
 ip access-group GUEST_IN in
```

Then run the [verification tests](verification.md) and save with `write memory`.
