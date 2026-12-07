# CCNA 200-301 Blueprint Mapping

| Domain (weight) | Topic | Where in this lab |
|-----------------|-------|-------------------|
| 1.0 Network Fundamentals (20%) | 1.1 Network components (routers, L2/L3 switches, endpoints, servers) | whole topology |
| | 1.2 Topology architectures (2-tier campus, WAN, SOHO) | HQ collapsed core/distribution + access, branch |
| | 1.3 Interfaces & cabling | `topology.md` cabling table |
| | 1.6 IPv4 addressing & subnetting | `addressing-plan.md` VLSM |
| | 1.7 Private IPv4 | RFC1918 internal, NAT |
| | 1.8/1.9 IPv6 addressing, types (GUA, link-local), SLAAC | ISP/R1/R2, PC4 |
| | 1.10 Verify IP params on clients | `ipconfig`, verification §6 |
| | 1.13 Switching concepts (MAC table, flooding) | `show mac address-table` on SW2 |
| 2.0 Network Access (20%) | 2.1 VLANs (access ports, inter-VLAN) | Phases 2 & 5 |
| | 2.2 Trunks, 802.1Q, native VLAN | Phase 3 |
| | 2.3 CDP / LLDP | Phase 10 |
| | 2.4 EtherChannel (LACP) | Po1, Po2 |
| | 2.5 Rapid PVST+ (root, port roles, PortFast, BPDU Guard) | Phase 4 |
| | 2.6–2.9 Wireless / WLC | *not included – optional extension: add a WLC + AP on VLAN 30/99* |
| 3.0 IP Connectivity (25%) | 3.1 Routing table components | `show ip route` analysis |
| | 3.2 Forwarding decision (longest match, AD, metric) | floating static, O vs S routes |
| | 3.3 IPv4/IPv6 static (default, network, host, floating) | R1, R2, ISP |
| | 3.4 OSPFv2 single area (neighbours, P2P, DR/BDR, router-ID) | Phase 6 |
| | 3.5 FHRP concepts | *extension: add SW1b with HSRP* |
| 4.0 IP Services (10%) | 4.1 NAT static + pools/PAT | R1 |
| | 4.2 NTP client/server | Phase 10 |
| | 4.3 DHCP & DNS roles | R1/R2 pools, SRV1 DNS |
| | 4.4 SNMP | RO community + ACL |
| | 4.5 Syslog (facilities, levels) | `logging trap informational` |
| | 4.6 DHCP client & relay | SW1 `ip helper-address` |
| | 4.7 QoS concepts | *discussion only* |
| | 4.8 SSH remote access | Phase 1 |
| | 4.9 TFTP/FTP | extension: `copy run tftp:` to SRV1 |
| 5.0 Security Fundamentals (15%) | 5.3 Device access control (local passwords) | Phase 1 |
| | 5.6 ACLs (standard & extended) | `MGMT_ONLY`, `SALES_IN`, `NAT_INSIDE` |
| | 5.7 L2 security (DHCP snooping, DAI, port security) | Phase 9 |
| | 5.8 AAA concepts | local AAA (`login local`) |
| 6.0 Automation & Programmability (10%) | 6.x Config as data, JSON, automation tools | `tools/validate_plan.py`, `--json` output |
