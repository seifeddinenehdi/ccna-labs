# Topology

## Physical cabling

| # | Device A | Interface A | Device B | Interface B | Purpose |
|---|----------|-------------|----------|-------------|---------|
| 1 | ISP | G0/0 | R1 | G0/0 | Internet uplink |
| 2 | R1 | G0/1 | SW1 | Gi1/0/24 | Routed HQ core link |
| 3 | R1 | G0/2 | R2 | G0/2 | Private WAN |
| 4 | SW1 | Gi1/0/1 | SW2 | Gi0/1 | Po1 member |
| 5 | SW1 | Gi1/0/2 | SW2 | Gi0/2 | Po1 member |
| 6 | SW1 | Gi1/0/3 | SW3 | Gi0/1 | Po2 member |
| 7 | SW1 | Gi1/0/4 | SW3 | Gi0/2 | Po2 member |
| 8 | R2 | G0/1 | SW4 | Gi0/1 | Branch 802.1Q trunk |
| 9 | SW2 | Fa0/1 | PC1 | Fa0 | VLAN 10 SALES |
| 10 | SW2 | Fa0/13 | PC2 | Fa0 | VLAN 20 ENGINEERING |
| 11 | SW3 | Fa0/1 | SRV1 | Fa0 | VLAN 30 SERVERS |
| 12 | SW3 | Fa0/6 | PC3 | Fa0 | VLAN 20 ENGINEERING |
| 13 | SW4 | Fa0/1 | PC4 | Fa0 | VLAN 40 BRANCH-USERS |

## Logical L3 diagram

```
            203.0.113.0/30           Lo0 192.0.2.1/32 (Internet host)
   [R1]-----------------------[ISP]  198.51.100.0/29 -> static route to R1
     |  \  10.0.0.4/30 (OSPF)
     |   \__________________________[R2]--+-- G0/1.40  10.20.40.0/24  (+2001:db8:acad:40::/64)
     | 10.0.0.0/30 (OSPF)                 +-- G0/1.99  10.20.99.0/28
   [SW1] SVIs: V10 10.10.10.0/24  V20 10.10.20.0/24  V30 10.10.30.0/26  V99 10.10.99.0/28
```

## VLAN design

| VLAN | Name | Site | Subnet | Gateway | Ports |
|------|------|------|--------|---------|-------|
| 10 | SALES | HQ | 10.10.10.0/24 | SW1 .1 | SW2 Fa0/1-12 |
| 20 | ENGINEERING | HQ | 10.10.20.0/24 | SW1 .1 | SW2 Fa0/13-20, SW3 Fa0/6-20 |
| 30 | SERVERS | HQ | 10.10.30.0/26 | SW1 .1 | SW3 Fa0/1-5 |
| 99 | MANAGEMENT | HQ | 10.10.99.0/28 | SW1 .1 | SVIs only |
| 40 | BRANCH-USERS | Branch | 10.20.40.0/24 | R2 .1 | SW4 Fa0/1-20 |
| 99 | MANAGEMENT | Branch | 10.20.99.0/28 | R2 .1 | SVI only |
| 666 | BLACKHOLE | both | — | — | all unused ports |
| 999 | NATIVE | both | — | — | trunk native, no hosts |

VLAN 99 exists at both sites with different subnets: VLANs are locally significant and
the sites are separated by a routed WAN.

## Trunk allowed lists

| Trunk | Allowed VLANs | Native |
|-------|---------------|--------|
| SW1 Po1 ↔ SW2 | 10,20,99,999 | 999 |
| SW1 Po2 ↔ SW3 | 20,30,99,999 | 999 |
| R2 G0/1 ↔ SW4 Gi0/1 | 40,99,999 | 999 |

## Spanning tree

- Mode `rapid-pvst` on all switches.
- SW1: `spanning-tree vlan 10,20,30,99,999 root primary` (priority 24576).
- Access switches keep default priority 32768. Because each access switch has a single
  logical uplink (EtherChannel), no ports should be blocking at HQ — verify this.
