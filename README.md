Device models in this guide use Packet Tracer names (2911 routers, 3650 L3 switch,
2960 access switches).

```
                         ( INTERNET  Lo0 192.0.2.1 )
                                     |
                                  [ ISP ]
                          G0/0 203.0.113.1/30
                                     |
                          G0/0 203.0.113.2/30   NAT outside
   HQ                             [ R1 ]  ---------- G0/2 10.0.0.5/30 ---- 10.0.0.6/30 G0/2 [ R2 ]  BRANCH
                         G0/1 10.0.0.1/30 (OSPF area 0, NAT inside)        OSPF area 0     G0/1 (802.1Q trunk,
                                     |                                                    router-on-a-stick)
                       Gi1/0/24 10.0.0.2/30 (routed)                                          |
                              [ SW1  L3 dist ]  SVIs 10/20/30/99, STP root          Gi0/1 [ SW4 ]
                      Po1 (LACP)  /        \  Po2 (LACP)                                 Fa0/1 |
                      [ SW2 access ]        [ SW3 access ]                                 [ PC4 ] VLAN 40
                     Fa0/1 |   | Fa0/13    Fa0/1 |   | Fa0/6
                      [PC1]   [PC2]        [SRV1]   [PC3]
                     VLAN10  VLAN20        VLAN30   VLAN20
```

## How this was built

The lab design, documentation and reference configs were drafted with AI assistance.
I built, configured, verified, broke and troubleshot the network myself in Cisco Packet Tracer.
My own work (screenshots, saved `.pkt` file, troubleshooting notes) is recorded in
[`build-log.md`](build-log.md) and in the `evidence/` folder.

## Repository layout

| Path | Contents |
|------|----------|
| `build-log.md` | My build diary: progress per phase, problems hit and how I fixed them |
| `evidence/` | Screenshots, show-command output and the saved Packet Tracer `.pkt` file |
| `docs/requirements.md` | The lab specification: functional + security requirements, hardware/software list |
| `docs/topology.md` | Physical cabling table, logical (L2/L3) design, VLAN and STP design |
| `docs/addressing-plan.md` | Full IPv4/IPv6 addressing, DHCP scopes, NAT mappings |
| `docs/lab-guide.md` | Step-by-step build guide in 10 phases (do it yourself before peeking at configs) |
| `docs/verification.md` | `show` commands + expected results for every feature, end-to-end test matrix |
| `docs/troubleshooting-challenges.md` | 12 break/fix tickets to inject faults and practise troubleshooting |
| `docs/ccna-blueprint-mapping.md` | Map of every CCNA 200-301 domain to where it is practised in this lab |
| `configs/*.txt` | Complete reference ("solution") configurations for all 7 network devices |
| `tools/validate_plan.py` | Offline checker: parses the configs, verifies subnets/links/VLANs are consistent |

## Quick start

1. Read `docs/requirements.md` and `docs/topology.md`.
2. Place devices and cable them exactly as in the cabling table.
3. Work through `docs/lab-guide.md` phase by phase **without** looking at `configs/`.
4. Verify each phase with `docs/verification.md`.
5. Stuck? Compare with the reference config in `configs/<DEVICE>.txt`
   (each file can be pasted straight into the CLI from global config mode).
6. When everything works, save (`copy run start`) and attack the tickets in
   `docs/troubleshooting-challenges.md`.

Validate the reference plan offline (Python 3.8+, no dependencies):

```bash
python3 tools/validate_plan.py
```

## Features covered

- **Switching:** VLANs, 802.1Q trunks, native VLAN, DTP disabled, VTP transparent,
  LACP EtherChannel, Rapid-PVST+ with deterministic root, PortFast/BPDU Guard, CDP/LLDP
- **Routing:** Inter-VLAN routing via **SVIs** (HQ) and **router-on-a-stick** (branch),
  single-area **OSPFv2** (router-IDs, passive interfaces, point-to-point links, default-route
  injection), IPv4/IPv6 **static and floating static** routes
- **IP services:** DHCP server + relay, **NAT/PAT** + static NAT, NTP, Syslog, SNMP, DNS lookup
- **Security:** SSH v2 only, local AAA, enable secret, VTY ACL, extended ACL, port security,
  DHCP snooping, Dynamic ARP Inspection, unused-port hardening, login brute-force protection
- **IPv6:** dual-stack WAN and branch, SLAAC, static/default routes
- **Automation (blueprint domain 6):** `tools/validate_plan.py` as an intro to config-as-data

## Default credentials (lab only!)

| Item | Value |
|------|-------|
| Local user | `admin` / `Cisco123!` (privilege 15) |
| Enable secret | `Class123!` |
| Console password | via local login |
| SNMP RO community | `CCNA-RO` (restricted by ACL) |

> Change these for anything other than an isolated lab.
