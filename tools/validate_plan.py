#!/usr/bin/env python3
"""Offline consistency checker for the CCNA lab reference configs.

Parses configs/*.txt (IOS syntax) into structured data and verifies that the
addressing, VLAN, OSPF and DHCP design is internally consistent.

Usage:  python3 tools/validate_plan.py [--json] [--configs DIR]
Exit code 0 = all checks passed, 1 = at least one failure.
"""
import argparse
import ipaddress
import json
import re
import sys
from pathlib import Path


INTERNAL = ipaddress.ip_network("10.0.0.0/8")  # enterprise space carried in OSPF


def expand_vlans(spec):
    out = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out.update(range(int(a), int(b) + 1))
        elif part:
            out.add(int(part))
    return out


def parse(path):
    dev = {"hostname": None, "interfaces": {}, "vlans": set(), "ospf": [],
           "helpers": [], "pools": [], "gateway": None, "access_vlans": set(),
           "trunk_vlans": set(), "native": set(), "ipv6_addrs": []}
    ctx = None
    for raw in path.read_text().splitlines():
        line = raw.rstrip()
        if not line or line.startswith("!"):
            continue
        top = not line.startswith(" ")
        s = line.strip()
        if top:
            ctx = None
            if m := re.match(r"hostname (\S+)", s):
                dev["hostname"] = m.group(1)
            elif m := re.match(r"vlan (\d+)$", s):
                dev["vlans"].add(int(m.group(1)))
            elif m := re.match(r"interface (?:range )?(.+)", s):
                ctx = ("if", m.group(1))
                dev["interfaces"].setdefault(m.group(1), {})
            elif s.startswith("router ospf"):
                ctx = ("ospf", None)
            elif m := re.match(r"ip dhcp pool (\S+)", s):
                ctx = ("pool", m.group(1))
                dev["pools"].append({"name": m.group(1)})
            elif m := re.match(r"ip default-gateway (\S+)", s):
                dev["gateway"] = ipaddress.ip_address(m.group(1))
            continue
        if ctx is None:
            continue
        kind, name = ctx
        if kind == "if":
            intf = dev["interfaces"][name]
            if m := re.match(r"ip address (\S+) (\S+)$", s):
                intf["ip"] = ipaddress.ip_interface(f"{m.group(1)}/{m.group(2)}")
            elif m := re.match(r"ipv6 address (\S+/\d+)", s):
                dev["ipv6_addrs"].append((name, ipaddress.ip_interface(m.group(1))))
            elif m := re.match(r"ip helper-address (\S+)", s):
                dev["helpers"].append((name, ipaddress.ip_address(m.group(1))))
            elif m := re.match(r"switchport access vlan (\d+)", s):
                dev["access_vlans"].add(int(m.group(1)))
            elif m := re.match(r"switchport trunk allowed vlan (\S+)", s):
                dev["trunk_vlans"] |= expand_vlans(m.group(1))
            elif m := re.match(r"switchport trunk native vlan (\d+)", s):
                dev["native"].add(int(m.group(1)))
            elif m := re.match(r"encapsulation dot1Q (\d+)", s):
                intf["dot1q"] = int(m.group(1))
        elif kind == "ospf":
            if m := re.match(r"network (\S+) (\S+) area (\S+)", s):
                dev["ospf"].append(ipaddress.ip_network(f"{m.group(1)}/{m.group(2)}"))
        elif kind == "pool":
            pool = dev["pools"][-1]
            if m := re.match(r"network (\S+) (\S+)", s):
                pool["network"] = ipaddress.ip_network(f"{m.group(1)}/{m.group(2)}")
            elif m := re.match(r"default-router (\S+)", s):
                pool["gw"] = ipaddress.ip_address(m.group(1))
    return dev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", default=Path(__file__).resolve().parent.parent / "configs")
    ap.add_argument("--json", action="store_true", help="emit results as JSON")
    args = ap.parse_args()

    devices = {}
    for f in sorted(Path(args.configs).glob("*.txt")):
        d = parse(f)
        devices[d["hostname"] or f.stem] = d
    results = []

    def check(name, ok, detail=""):
        results.append({"check": name, "pass": bool(ok), "detail": detail})

    # 1. Hostname matches file name
    for f in sorted(Path(args.configs).glob("*.txt")):
        check(f"hostname {f.stem}", f.stem in devices, "")

    # Collect all IPv4 interfaces
    addrs = [(h, i, d["ip"]) for h, dev in devices.items()
             for i, d in dev["interfaces"].items() if "ip" in d]

    # 2. Unique addresses
    seen = {}
    for h, i, ip in addrs:
        key = ip.ip
        check(f"unique IP {key}", key not in seen, f"{h} {i}" + (f" duplicates {seen.get(key)}" if key in seen else ""))
        seen[key] = f"{h} {i}"

    # 3. Subnets: identical or disjoint; point-to-point links have exactly 2 ends on distinct devices
    nets = {}
    for h, i, ip in addrs:
        nets.setdefault(ip.network, []).append((h, i))
    netlist = list(nets)
    for a in range(len(netlist)):
        for b in range(a + 1, len(netlist)):
            n1, n2 = netlist[a], netlist[b]
            check(f"no overlap {n1} / {n2}", not n1.overlaps(n2))
    for n, ends in nets.items():
        if n.prefixlen == 30:
            ok = len(ends) == 2 and ends[0][0] != ends[1][0]
            check(f"p2p link {n}", ok, ", ".join(f"{h}:{i}" for h, i in ends))
        for h, i in ends:
            if n.prefixlen >= 31:
                continue
            ip = devices[h]["interfaces"][i]["ip"].ip
            check(f"host address {h} {i}", ip not in (n.network_address, n.broadcast_address))

    # 4. OSPF: every internal interface of an OSPF speaker is covered by a network statement
    for h, dev in devices.items():
        if not dev["ospf"]:
            continue
        for i, d in dev["interfaces"].items():
            if "ip" not in d or d["ip"].ip not in INTERNAL:
                continue
            covered = any(d["ip"].ip in n for n in dev["ospf"])
            check(f"OSPF covers {h} {i}", covered, str(d["ip"]))

    # 5. VLAN consistency on switches / router-on-a-stick
    for h, dev in devices.items():
        if dev["vlans"]:
            for v in sorted(dev["access_vlans"] | dev["trunk_vlans"] | dev["native"]):
                check(f"{h} VLAN {v} defined", v in dev["vlans"])
            svis = {int(i[4:]) for i in dev["interfaces"] if re.fullmatch(r"Vlan\d+", i)}
            for v in sorted(svis - {1}):
                check(f"{h} SVI Vlan{v} has VLAN", v in dev["vlans"])
        for i, d in dev["interfaces"].items():
            if "dot1q" in d:
                peer_ok = any(d["dot1q"] in o["trunk_vlans"] for o in devices.values() if o is not dev)
                check(f"{h} {i} dot1Q {d['dot1q']} carried on peer trunk", peer_ok)

    # 6. Default gateways on L2 switches exist and are on-link
    all_ips = {ip.ip: (h, i, ip) for h, i, ip in addrs}
    for h, dev in devices.items():
        gw = dev["gateway"]
        if gw:
            own = [d["ip"] for d in dev["interfaces"].values() if "ip" in d]
            check(f"{h} default-gateway {gw} exists", gw in all_ips)
            check(f"{h} default-gateway on-link", any(gw in ip.network for ip in own))

    # 7. DHCP: pools match a gateway interface; helpers point to a server with a pool for that SVI's subnet
    pools = [(h, p) for h, dev in devices.items() for p in dev["pools"]]
    for h, p in pools:
        gw_ok = p.get("gw") in all_ips and all_ips[p["gw"]][2].network == p.get("network")
        check(f"DHCP pool {h}/{p['name']} default-router is a real gateway", gw_ok)
    for h, dev in devices.items():
        for i, helper in dev["helpers"]:
            subnet = dev["interfaces"][i]["ip"].network
            server = all_ips.get(helper)
            ok = server is not None and any(p.get("network") == subnet
                                            for p in devices[server[0]]["pools"])
            check(f"{h} {i} helper {helper} serves {subnet}", ok)

    # 8. IPv6 uniqueness
    v6 = [str(a.ip) for _, dev in devices.items() for _, a in dev["ipv6_addrs"]]
    check("IPv6 addresses unique", len(v6) == len(set(v6)), f"{len(v6)} global addresses")

    failed = [r for r in results if not r["pass"]]
    if args.json:
        print(json.dumps({"devices": sorted(devices), "results": results,
                          "failed": len(failed)}, indent=2))
    else:
        for r in results:
            if not r["pass"]:
                print(f"FAIL  {r['check']}  {r['detail']}")
        print(f"{len(results) - len(failed)}/{len(results)} checks passed "
              f"across {len(devices)} devices")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
