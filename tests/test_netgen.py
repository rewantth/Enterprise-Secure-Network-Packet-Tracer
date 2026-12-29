"""Tests for tools/netgen.py and for the claims the docs make about the ACLs."""

import copy
import ipaddress
import re
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import netgen  # noqa: E402

DATA = yaml.safe_load((ROOT / "network.yaml").read_text(encoding="utf-8"))


def design(change=None):
    data = copy.deepcopy(DATA)
    if change:
        change(data)
    return netgen.Design(data)


def ping_allowed(model, vlan, source, destination, kind):
    """Would the inbound ACL on `vlan` pass this ICMP packet?

    Covers only the rule forms used in network.yaml.
    """
    acl = next(a for a in model.data["acls"] if a["vlan"] == vlan)
    for rule in acl["rules"]:
        words = model.expand(rule).split()
        action = words.pop(0)
        if action == "remark":
            continue
        if words.pop(0) not in ("ip", "icmp"):
            continue

        def matches(ip):
            first = words.pop(0)
            if first == "any":
                found = True
            elif first == "host":
                found = ip == ipaddress.ip_address(words.pop(0))
            else:
                net = ipaddress.ip_network(f"{first}/{words.pop(0)}")
                found = ip in net
            if words[:1] == ["eq"]:
                del words[:2]
            return found

        source_ok = matches(source)
        destination_ok = matches(destination)
        if source_ok and destination_ok and (not words or words[0] == kind):
            return action == "permit"
    return False


# Row and column names used in docs/verification.md.
ZONES = {
    "Admin": ("ADMIN", "192.168.10.21"),
    "HR": ("HR", "192.168.20.21"),
    "IT": ("IT", "192.168.30.21"),
    "Finance": ("FINANCE", "192.168.40.21"),
    "Guest": ("GUEST", "192.168.50.21"),
    "DMZ": ("DMZ_SERVERS", "192.168.60.20"),
    "Switch management": ("MANAGEMENT", "192.168.99.11"),
}


def ping(model, source, destination):
    source_vlan, source_ip = ZONES[source]
    destination_vlan, destination_ip = ZONES[destination]
    a = ipaddress.ip_address(source_ip)
    b = ipaddress.ip_address(destination_ip)
    return ping_allowed(model, source_vlan, a, b, "echo") and ping_allowed(
        model, destination_vlan, b, a, "echo-reply"
    )


def gateway_ping(model, zone):
    vlan, ip = ZONES[zone]
    return ping_allowed(
        model, vlan, ipaddress.ip_address(ip), model.gateway(vlan), "echo"
    )


def add_rule(acl_name, rule):
    """Insert a rule above the first deny."""

    def change(data):
        rules = next(a for a in data["acls"] if a["name"] == acl_name)["rules"]
        first_deny = next(i for i, r in enumerate(rules) if r.startswith("deny"))
        rules.insert(first_deny, rule)

    return change


class Generator(unittest.TestCase):
    def test_committed_files_are_current(self):
        for path, text in netgen.outputs(design(), ROOT).items():
            with self.subTest(path=path.name):
                self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_one_config_per_device(self):
        self.assertEqual(len(netgen.generate_configs(design())), 7)

    def test_new_access_port_reaches_both_ends_of_the_trunk(self):
        def change(data):
            data["access_switches"][0]["ports"].append(
                {"port": "FastEthernet0/3", "device": "Visitor", "vlan": "GUEST",
                 "max_mac": 1}
            )

        configs = netgen.generate_configs(design(change))
        line = "switchport trunk allowed vlan 10,50,99,999"
        self.assertIn(line, configs["admin-switch.txt"])
        self.assertIn(line, configs["core-switch.txt"])
        self.assertIn("range FastEthernet0/4 - 23", configs["admin-switch.txt"])

    def test_renumbering_a_subnet_updates_everything(self):
        def change(data):
            data["vlans"][1]["subnet"] = "192.168.21.0/24"

        core = netgen.generate_configs(design(change))["core-switch.txt"]
        self.assertNotIn("192.168.20.", core)
        self.assertIn("default-router 192.168.21.1", core)
        self.assertIn("deny ip 192.168.21.0 0.0.0.255", core)
        self.assertIn("network 192.168.21.0 0.0.0.255 area 0", core)

    def test_diagram_names_every_device(self):
        diagram = netgen.mermaid(design())
        for switch in DATA["access_switches"]:
            self.assertIn(switch["name"], diagram)
            for port in switch["ports"]:
                self.assertIn(port["device"], diagram)


class Validation(unittest.TestCase):
    def rejects(self, message, change):
        with self.assertRaisesRegex(netgen.DesignError, message):
            design(change)

    def test_overlapping_subnets(self):
        def change(data):
            data["vlans"][1]["subnet"] = "192.168.10.128/25"

        self.rejects("overlap", change)

    def test_duplicate_address(self):
        def change(data):
            data["access_switches"][1]["management_ip"] = "192.168.99.11"

        self.rejects("assigned to", change)

    def test_server_outside_its_vlan(self):
        def change(data):
            data["servers"]["Web-Server"]["ip"] = "192.168.10.200"

        self.rejects("is not in VLAN", change)

    def test_core_port_used_twice(self):
        def change(data):
            data["access_switches"][1]["core_port"] = "FastEthernet0/1"

        self.rejects("used twice", change)

    def test_unknown_name_in_a_rule(self):
        self.rejects("unknown VLAN", add_rule("HR_IN", "permit ip {HR} {SALES}"))


class DocumentedBehaviour(unittest.TestCase):
    def test_ping_table_matches_the_rules(self):
        text = (ROOT / "docs" / "verification.md").read_text(encoding="utf-8")
        table = text.split("| From \\ To |", 1)[1].split("\n\n", 1)[0]
        header, _, *rows = table.splitlines()
        columns = [c.strip() for c in header.split("|") if c.strip()]
        model = design()
        checked = 0
        for row in rows:
            cells = [c.strip() for c in row.strip("|").split("|")]
            for column, expected in zip(columns, cells[1:]):
                if expected == "same VLAN":
                    continue
                self.assertIn(expected, ("yes", "no"))
                with self.subTest(source=cells[0], destination=column):
                    self.assertEqual(ping(model, cells[0], column), expected == "yes")
                checked += 1
        self.assertEqual(checked, 36)

    def test_known_problem_gateway_pings(self):
        model = design()
        blocked = {z for z in ZONES if not gateway_ping(model, z)}
        self.assertEqual(
            blocked, {"HR", "Finance", "Guest", "DMZ", "Switch management"}
        )
        fixed = design(
            add_rule("GUEST_IN", "permit icmp {GUEST} host 192.168.50.1 echo")
        )
        self.assertTrue(gateway_ping(fixed, "Guest"))

    def test_known_problem_it_cannot_ping_guests(self):
        self.assertFalse(ping(design(), "IT", "Guest"))
        fixed = design(add_rule("GUEST_IN", "permit icmp {GUEST} {IT} echo-reply"))
        self.assertTrue(ping(fixed, "IT", "Guest"))


class ReadmeMarkers(unittest.TestCase):
    def test_missing_markers_are_reported(self):
        with self.assertRaises(netgen.DesignError):
            netgen.update_readme("# no markers", "diagram")

    def test_text_outside_the_markers_is_kept(self):
        text = f"a\n{netgen.DIAGRAM_START}\nold\n{netgen.DIAGRAM_END}\nb\n"
        result = netgen.update_readme(text, "new")
        self.assertTrue(result.startswith("a\n"))
        self.assertTrue(result.endswith("\nb\n"))
        self.assertIsNone(re.search("old", result))


if __name__ == "__main__":
    unittest.main()
