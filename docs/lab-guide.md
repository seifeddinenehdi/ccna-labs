# Build Guide (10 phases)

Work phase by phase. After each phase run the matching checks in `verification.md`.
Try every task yourself first; reference answers are in `../configs/`.

## Phase 0 – Build the physical topology
1. Place devices from `requirements.md` §2. On the 2911s nothing extra is needed.
2. Cable exactly per `topology.md` (13 links). Rename devices' display names.
3. Configure SRV1 statically: 10.10.30.10/26, GW 10.10.30.1, DNS 127.0.0.1 → enable
   DNS (record `www.acme.lab A 10.10.30.10`), HTTP and Syslog services.
4. Set PC1–PC4 to DHCP (PC4 also IPv6 *Automatic*).

## Phase 1 – Base device hardening (all 7 devices)
hostname, `no ip domain-lookup`, domain name, `enable secret`, `service password-encryption`,
local user, MOTD banner, console `login local` + `logging synchronous`,
RSA 2048 keys, `ip ssh version 2`, VTY `transport input ssh`, `login block-for`.
> Why: SSH needs a hostname *and* a domain name before you can generate keys.

## Phase 2 – VLANs & access ports (SW1–SW4)
VTP transparent, create VLANs, assign access ports, PortFast + BPDU Guard,
shut unused ports into VLAN 666.

## Phase 3 – Trunks & EtherChannel
1. SW1↔SW2/SW3: configure **member ports first**, then `channel-group N mode active`.
2. Static trunks, `nonegotiate`, native 999, allowed lists per `topology.md`.
3. SW4 Gi0/1 trunk toward R2.
> Pitfall: mismatched native VLANs produce CDP "native VLAN mismatch" messages and
> mismatched allowed lists/speeds put members into *suspended* (s) state.

## Phase 4 – Spanning tree
`spanning-tree mode rapid-pvst` everywhere, `root primary` on SW1. Confirm SW1 is root
for every VLAN and access-port roles are *Desg FWD*.

## Phase 5 – Inter-VLAN routing
1. SW1: `ip routing`, SVIs, routed port Gi1/0/24.
2. R2: subinterfaces .40, .99, .999 (`native`) on G0/1.
3. L2 switches: VLAN 99 SVI + `ip default-gateway`.
Test: PC1 → 10.10.20.1, PC4 → 10.20.40.1 (use static IPs temporarily until Phase 7).

## Phase 6 – OSPF & static routing
1. Interface addressing on R1, R2, ISP.
2. OSPF process 1 / area 0 with router-IDs; `ip ospf network point-to-point` on /30s;
   passive interfaces on LAN SVIs/subinterfaces.
3. R1 static default → ISP + `default-information originate`.
4. R2 floating static default AD 250.
> Why point-to-point? No DR/BDR election and faster adjacency on a 2-router segment.

## Phase 7 – DHCP
R1 pools HQ-SALES / HQ-ENG, R2 pool BR-USERS, exclusions, SW1 `ip helper-address 10.0.0.1`
on VLAN 10 and 20. Renew PCs (`ipconfig /renew`).

## Phase 8 – NAT & IPv6
1. R1: `ip nat inside`/`outside`, ACL `NAT_INSIDE`, PAT overload, static NAT for SRV1.
2. ISP: route 198.51.100.0/29 → R1 (and **no** route for 10/8).
3. IPv6: `ipv6 unicast-routing` on ISP/R1/R2, addresses, link-locals, static routes.

## Phase 9 – Security features
Port security, DHCP snooping (+ `no ip dhcp snooping information option`), DAI,
ACLs `MGMT_ONLY` (VTY), `SALES_IN` (SW1 VLAN 10 inbound).
> Order matters: enable DHCP snooping and let PCs re-lease **before** enabling DAI,
> otherwise DAI drops ARP from hosts with no binding.
> Extended ACL placement: close to the source → SW1 VLAN 10 SVI inbound.

## Phase 10 – Management services
NTP (R1 master, others clients), syslog to SRV1, SNMP RO with ACL, LLDP, CDP off toward ISP.
Finally `copy running-config startup-config` on every device and run the full
end-to-end matrix in `verification.md` §10.

## Platform notes
- **GNS3/EVE-NG (IOSv/IOSvL2):** interfaces are Gi0/0–Gi0/3 etc.; IOSvL2 needs
  `switchport trunk encapsulation dot1q` before `switchport mode trunk`. DAI/port-security
  behave as on hardware. Use a Linux/VPCS node as hosts; VPCS: `ip dhcp`.
- **Packet Tracer:** `ntp master` is not supported on routers in some versions — in that case
  configure SRV1 as the NTP server and point devices to 10.10.30.10.
  `login block-for`, `lldp` and SNMP ACLs may be partially supported; ignore errors on those lines.
