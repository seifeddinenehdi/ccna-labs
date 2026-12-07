# Lab Requirements

## 1. Scenario

*Acme Corp* has a headquarters campus and a small branch office. You are the network
engineer tasked with building the network from bare metal. HQ must reach the branch over a
private WAN link, both sites must reach the Internet through HQ, and the network must be
secured and manageable to the standard expected of a CCNA-level engineer.

## 2. Equipment

| Qty | Device | Model (Packet Tracer) | Role |
|-----|--------|-----------------------|------|
| 1 | ISP | Cisco 2911 | Simulated Internet provider |
| 1 | R1 | Cisco 2911 | HQ edge router: NAT, DHCP server, OSPF ASBR, NTP master |
| 1 | R2 | Cisco 2911 | Branch router: router-on-a-stick, DHCP server, IPv6 |
| 1 | SW1 | Cisco 3650-24PS | HQ distribution / L3 switch, STP root |
| 2 | SW2, SW3 | Cisco 2960-24TT | HQ access switches |
| 1 | SW4 | Cisco 2960-24TT | Branch access switch |
| 4 | PC1–PC4 | PC | End hosts (DHCP clients) |
| 1 | SRV1 | Server | HQ server: Syslog, HTTP, DNS, published via static NAT |

Cables: copper straight-through for all links (auto-MDIX), console cable as needed.

Alternative platforms: GNS3/EVE-NG (IOSv + IOSvL2 images) or Cisco Modeling Labs.
On IOSv/IOSvL2 rename interfaces (e.g. `Gi0/0`, `Gi0/1`, ...) and see notes in `lab-guide.md`.

## 3. Functional requirements

### 3.1 Layer 2 (HQ and branch)
- **L2-1** Create VLANs 10 SALES, 20 ENGINEERING, 30 SERVERS, 99 MANAGEMENT,
  666 BLACKHOLE, 999 NATIVE at HQ; VLANs 40 BRANCH-USERS, 99, 666, 999 at the branch.
- **L2-2** VTP mode transparent on every switch.
- **L2-3** All inter-switch links are static 802.1Q trunks, DTP disabled (`nonegotiate`),
  native VLAN 999, allowed VLANs pruned to only those required.
- **L2-4** SW1↔SW2 and SW1↔SW3 each use a 2-port **LACP** EtherChannel (Po1, Po2).
- **L2-5** Rapid-PVST+ everywhere; SW1 is root primary for all HQ VLANs.
- **L2-6** All access ports: static access mode, PortFast, BPDU Guard.
- **L2-7** All unused ports: assigned to VLAN 666, shut down, description `UNUSED`.
- **L2-8** LLDP enabled; CDP disabled on the Internet-facing interface.

### 3.2 Layer 3
- **L3-1** HQ inter-VLAN routing on SW1 using SVIs (`ip routing`).
- **L3-2** Branch inter-VLAN routing on R2 using router-on-a-stick (802.1Q subinterfaces).
- **L3-3** SW1–R1 link is a routed (`no switchport`) /30.
- **L3-4** OSPFv2 process 1, single area 0, on R1, R2, SW1. Manual router-IDs
  (R1 1.1.1.1, R2 2.2.2.2, SW1 11.11.11.11). Point-to-point network type on /30 links.
  `passive-interface` on all LAN-facing interfaces.
- **L3-5** R1 has a static default route to ISP and advertises it into OSPF.
- **L3-6** R2 has a **floating static** default route (AD 250) to R1 as backup to OSPF.
- **L3-7** ISP has NO routes to 10.0.0.0/8 (private space must be NATed).
- **L3-8** IPv6 dual-stack on ISP–R1, R1–R2 and branch VLAN 40; branch hosts use SLAAC;
  IPv6 reachability via static routes (default route on R2, summary route on ISP).

### 3.3 IP services
- **SVC-1** R1 is DHCP server for VLAN 10 and 20 (relayed by SW1 `ip helper-address`).
- **SVC-2** R2 is DHCP server for VLAN 40 (local).
- **SVC-3** First 10 addresses of each user scope are excluded.
- **SVC-4** PAT (NAT overload) on R1's outside interface for all 10.0.0.0/8 traffic.
- **SVC-5** Static NAT: SRV1 10.10.30.10 ↔ 198.51.100.2 (public block routed by ISP to R1).
- **SVC-6** R1 is NTP master (stratum 3); all devices sync to R1. Timezone UTC.
- **SVC-7** All devices send syslog (level informational) to SRV1; timestamps on logs.
- **SVC-8** SNMPv2c read-only community `CCNA-RO`, usable only from VLAN 99 networks.
- **SVC-9** Domain name `acme.lab`, DNS server 10.10.30.10.

### 3.4 Security
- **SEC-1** Hostname, `enable secret`, `service password-encryption`, MOTD banner.
- **SEC-2** Local user `admin` priv 15; console and VTY use `login local`.
- **SEC-3** SSH v2 only (RSA 2048), telnet disabled, VTY exec-timeout 10 min.
- **SEC-4** VTY access restricted by standard ACL `MGMT_ONLY` to 10.10.99.0/28,
  10.20.99.0/28 and the ENGINEERING VLAN 10.10.20.0/24.
- **SEC-5** `login block-for 120 attempts 3 within 60`.
- **SEC-6** Extended named ACL `SALES_IN` on SW1 VLAN 10 SVI: SALES may not reach any
  management subnet nor SSH anywhere; all else permitted.
- **SEC-7** Port security on every access port: max 2 MACs, sticky, violation `restrict`.
- **SEC-8** DHCP snooping on access switches for user VLANs; uplinks trusted;
  rate-limit untrusted ports to 10 pps.
- **SEC-9** Dynamic ARP Inspection on user VLANs (10, 20, 40); uplinks trusted.
- **SEC-10** Management only via VLAN 99 SVIs on L2 switches; switches use
  `ip default-gateway`.

## 4. Acceptance criteria
The lab is complete when every test in `verification.md` §10 (end-to-end matrix) passes and
`python3 tools/validate_plan.py` exits 0.
