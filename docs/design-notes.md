# Design notes

## Choices

A multilayer switch routes between VLANs so that local traffic stays off the edge router. Router-on-a-stick would also work at this size, but every routed packet would cross one router link twice.

The servers have their own VLAN so that access to them can be filtered, and so that a compromised server is not sitting inside a department.

Management addresses live in VLAN 99, apart from user subnets, and only IT may open SSH sessions to them.

DHCP runs on the core switch for all user VLANs, including guests. Servers and network devices use static addresses, which keeps ACL rules and tests predictable.

OSPF is more than two devices need. It is in the design to practise dynamic routing and default route advertisement.

Named ACLs such as `GUEST_IN` say what they are for, which numbered ACLs do not.

## Limits of the simulation

IOS ACLs are stateless, so the design has to permit return traffic by hand. A firewall would track sessions.

AAA and wireless support in Packet Tracer are simplified and vary by version. Local accounts stand in for RADIUS or TACACS+, and WPA2-PSK stands in for 802.1X.

There is one core switch, one router and one link to each access switch, so any of them failing takes part of the network down.

## What a production version would add

A stateful firewall between zones, 802.1X with a RADIUS server such as Cisco ISE, redundant core and uplinks with EtherChannel and HSRP, central syslog and monitoring, configuration backups, and a separate management network.
