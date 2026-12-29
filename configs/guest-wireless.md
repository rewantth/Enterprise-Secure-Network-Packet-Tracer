# Guest wireless configuration

This describes the reference design. The saved lab has a wired guest laptop on the admin switch and no access point.

## Goal

Configure a Linksys WRT300N or Packet Tracer wireless access point as a guest bridge into VLAN 50. The wireless device should not act as a separate DHCP/NAT router. Guest clients should receive IP addresses from the central DHCP pool on `Core-SW`.

## Placement

| Device | Port | Connected to | VLAN | Purpose |
| --- | --- | --- | ---: | --- |
| `Guest-AP` | LAN/Ethernet 1 | `DMZ-Server-SW Fa0/3` | 50 | Guest wireless bridge uplink |
| `Guest-PC1` | Wireless0 | `Guest-AP` | 50 | Guest wireless client |
| `Guest-PC2` | Wireless0 | `Guest-AP` | 50 | Guest wireless client |

## Switch port

On `DMZ-Server-SW`, port `Fa0/3` must be configured as an access port in VLAN 50.

Relevant switch configuration:

```text
interface FastEthernet0/3
 description Guest AP LAN port in VLAN 50
 switchport mode access
 switchport access vlan 50
 switchport port-security
 switchport port-security maximum 10
 switchport port-security mac-address sticky
 switchport port-security violation restrict
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
```

The MAC limit is higher on the AP uplink because several wireless client MAC addresses may appear behind this bridged access point.

## Access point steps

1. Click the `Guest-AP` device.
2. Connect the switch cable to one of the LAN/Ethernet ports, not the Internet/WAN port.
3. Open the device GUI or Config tab.
4. Set the local IP address to:
   - IP address: `192.168.50.2`
   - Subnet mask: `255.255.255.0`
   - Default gateway: `192.168.50.1`
5. Disable DHCP server if the option is available.
6. Disable NAT/routing behavior if the option is available.
7. Configure wireless settings:
   - SSID: `SecureWave-Guest`
   - Security: WPA2-PSK if supported
   - Passphrase: `GuestAccess2026`
8. Save settings.
9. Connect `Guest-PC1` and `Guest-PC2` to `SecureWave-Guest`.
10. On each guest client, set IP configuration to DHCP.

## Client check

On each guest client:

1. Open `Desktop > IP Configuration`.
2. Select `DHCP`.
3. Confirm the client receives:
   - IP address: `192.168.50.x`
   - Subnet mask: `255.255.255.0`
   - Default gateway: `192.168.50.1`
   - DNS server: `192.168.60.10`
4. Open `Command Prompt`.
5. Run:

```text
ipconfig
ping 192.168.50.1
ping 192.168.40.1
```

Expected results:

- Without ACLs, both pings succeed.
- With `GUEST_IN` as written, both fail. The deny for 192.168.0.0/16 covers the gateway too. See [known problems](../docs/security-controls.md#users-cannot-ping-their-own-gateway).

## Web test

If the DMZ Web Server is configured:

1. Open `Desktop > Web Browser` on a guest client.
2. Browse to:

```text
http://192.168.60.20
```

Expected result:

- The page should load if HTTP is enabled on the Web Server.

## DNS test

If DNS is configured:

1. Open `Desktop > Web Browser`.
2. Browse to:

```text
http://www.securewave.local
```

Expected result:

- The name should resolve to `192.168.60.20`.
- The Web Server page should load.

## Packet Tracer limits

Enterprise access points usually connect to a wireless controller and use WPA2 or WPA3 Enterprise with 802.1X. Packet Tracer wireless devices behave more like home routers, so the design bridges one into VLAN 50, turns its DHCP off, and filters on the core switch.
