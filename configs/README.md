# Reference configs

IOS-style configuration for the full design. It is a target to build toward. Nothing here was exported from the `.pkt` file.

The `.txt` files are generated from [network.yaml](../network.yaml) by [tools/netgen.py](../tools/netgen.py). Edit the YAML, not the output:

```powershell
python tools/netgen.py
```

`guest-wireless.md` is written by hand, since the access point is set up through its GUI.

| File | Device |
| --- | --- |
| [core-switch.txt](core-switch.txt) | Core-SW: VLANs, DHCP, ACLs, gateways, trunks, OSPF |
| [edge-router.txt](edge-router.txt) | Edge-Router: routed links, NAT, OSPF |
| [admin-switch.txt](admin-switch.txt) | Admin-SW |
| [hr-switch.txt](hr-switch.txt) | HR-SW |
| [it-switch.txt](it-switch.txt) | IT-SW |
| [finance-switch.txt](finance-switch.txt) | Finance-SW |
| [dmz-switch.txt](dmz-switch.txt) | DMZ-Server-SW |
| [guest-wireless.md](guest-wireless.md) | Guest access point |

## Before you paste

Check your cabling against the [port table](../docs/topology.md#ports-in-the-reference-design). The saved lab has trunks on core ports Fa0/6 and Fa0/7, and `core-switch.txt` shuts down Fa0/6 to Fa0/24.

Read the [known ACL problems](../docs/security-controls.md#known-problems-in-the-reference-acls).

Work on a copy of the `.pkt` file. Every config file ends with `write memory`.

## Passwords

The files set passwords for the simulation. Change them under `credentials` in the YAML before using any of this elsewhere.
