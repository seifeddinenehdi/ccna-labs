# Verification

## 1. Base / management
| Command | Device | Expect |
|---------|--------|--------|
| `show ip ssh` | all | SSH Enabled – version 2.0 |
| `show running-config \| include password\|secret` | all | no clear-text passwords |
| `ssh -l admin 10.10.99.2` from PC2 (VLAN 20) | — | login succeeds |
| same from PC1 (VLAN 10) | — | fails (SALES_IN denies SSH) |

## 2. VLANs and trunks
| Command | Device | Expect |
|---------|--------|--------|
| `show vlan brief` | SW1–4 | VLANs/names per `topology.md`, ports in correct VLAN, unused in 666 |
| `show interfaces trunk` | SW1–4 | Po1/Po2/Gi0/1 trunking, native 999, allowed list as designed |
| `show interfaces Fa0/1 switchport` | SW2 | Negotiation of Trunking: Off |

## 3. EtherChannel
`show etherchannel summary` on SW1 → `Po1(SU) LACP Gi1/0/1(P) Gi1/0/2(P)` and same for Po2.

## 4. STP
| Command | Expect |
|---------|--------|
| `show spanning-tree root` (SW1) | "This bridge is the root" for VLAN 10,20,30,99,999 |
| `show spanning-tree vlan 10` (SW2) | Root port Po1, access ports Desg FWD, `P2p Edge` |
| `show spanning-tree summary` | Mode rapid-pvst, BPDU Guard enabled on portfast ports |

## 5. Routing
| Command | Device | Expect |
|---------|--------|--------|
| `show ip ospf neighbor` | R1 | 2 neighbours FULL/ - (11.11.11.11, 2.2.2.2) – no DR/BDR |
| `show ip route ospf` | R2 | O 10.10.10.0/24, 10.10.20.0/24, 10.10.30.0/26, 10.10.99.0/28, 10.0.0.0/30 |
| `show ip route 0.0.0.0` | R2, SW1 | `O*E2 0.0.0.0/0` via R1 |
| `show ip protocols` | SW1 | Router ID 11.11.11.11, passive interfaces listed |
| `show ipv6 route` | R2 | `S ::/0` via 2001:DB8:ACAD:12::1 |
| Floating static: `shutdown` R1 `router ospf` → `no network 10.0.0.4 ...` then `show ip route` on R2 | R2 | `S* 0.0.0.0/0 [250/0]` appears; revert afterwards |

## 6. DHCP
| Command | Expect |
|---------|--------|
| PC `ipconfig` | PC1 10.10.10.11+, PC2/3 10.10.20.11+, PC4 10.20.40.11+ |
| `show ip dhcp binding` (R1/R2) | one binding per client |
| `show ip dhcp snooping binding` (SW2/3/4) | bindings on the correct port/VLAN |

## 7. NAT
From PC1 `ping 192.0.2.1`, then on R1:
- `show ip nat translations` → `icmp 203.0.113.2:x 10.10.10.11:x ...` plus static entry
  `--- 198.51.100.2 10.10.30.10`.
- From ISP: `ping 198.51.100.2` succeeds (static NAT); `ping 10.10.30.10` fails (no route).
- `show ip nat statistics` → hits increasing.

## 8. Security
| Test | Expect |
|------|--------|
| `show port-security` (SW2) | Fa0/1, Fa0/13 MaxSecureAddr 2, Action Restrict |
| `show port-security address` | sticky MACs learned |
| Connect a 3rd hub host to a port | SecurityViolation counter increments, port stays up |
| `show ip arp inspection vlan 10` | Enabled/Active |
| Rogue DHCP server on SW2 Fa0/5 | clients do not receive its leases (untrusted port) |
| `show access-lists SALES_IN` | matches on deny lines after tests from PC1 |

## 9. Services
`show ntp status` (Clock is synchronized), `show ntp associations`, `show logging`
(logging to 10.10.30.10), SRV1 Syslog tab shows messages, `show lldp neighbors`,
`show snmp community`.

## 10. End-to-end acceptance matrix

| # | From | To | Expected |
|---|------|----|----------|
| 1 | PC1 | 10.10.20.x (PC2) | ✅ |
| 2 | PC1 | 10.10.30.10 (SRV1) / `www.acme.lab` in browser | ✅ |
| 3 | PC1 | 10.10.99.2 (SW2 mgmt) | ❌ ACL |
| 4 | PC2 | `ssh -l admin 10.10.99.1` | ✅ |
| 5 | PC4 | PC1 | ✅ via WAN |
| 6 | PC4 | 192.0.2.1 | ✅ via NAT |
| 7 | PC4 | `ping 2001:db8:ffff::1` | ✅ IPv6 |
| 8 | ISP | 198.51.100.2 | ✅ static NAT |
| 9 | ISP | 10.10.30.10 | ❌ no route |
| 10 | PC3 | 10.20.99.2 (SW4 mgmt) | ✅ |
