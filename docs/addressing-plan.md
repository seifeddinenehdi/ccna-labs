# Addressing Plan

## IPv4 – infrastructure

| Device | Interface | IPv4 address | Mask | Notes |
|--------|-----------|--------------|------|-------|
| ISP | G0/0 | 203.0.113.1 | /30 | |
| ISP | Lo0 | 192.0.2.1 | /32 | "Internet" test host |
| R1 | G0/0 | 203.0.113.2 | /30 | NAT outside |
| R1 | G0/1 | 10.0.0.1 | /30 | to SW1, NAT inside |
| R1 | G0/2 | 10.0.0.5 | /30 | to R2, NAT inside |
| R2 | G0/2 | 10.0.0.6 | /30 | |
| R2 | G0/1.40 | 10.20.40.1 | /24 | Branch users gateway |
| R2 | G0/1.99 | 10.20.99.1 | /28 | Branch mgmt gateway |
| R2 | G0/1.999 | — | — | native VLAN, no IP |
| SW1 | Gi1/0/24 | 10.0.0.2 | /30 | routed port |
| SW1 | Vlan10 | 10.10.10.1 | /24 | |
| SW1 | Vlan20 | 10.10.20.1 | /24 | |
| SW1 | Vlan30 | 10.10.30.1 | /26 | |
| SW1 | Vlan99 | 10.10.99.1 | /28 | |
| SW2 | Vlan99 | 10.10.99.2 | /28 | default-gateway 10.10.99.1 |
| SW3 | Vlan99 | 10.10.99.3 | /28 | default-gateway 10.10.99.1 |
| SW4 | Vlan99 | 10.20.99.2 | /28 | default-gateway 10.20.99.1 |

## IPv4 – hosts

| Host | VLAN | Address | Gateway | DNS |
|------|------|---------|---------|-----|
| PC1 | 10 | DHCP (10.10.10.11–254) | 10.10.10.1 | 10.10.30.10 |
| PC2 | 20 | DHCP (10.10.20.11–254) | 10.10.20.1 | 10.10.30.10 |
| PC3 | 20 | DHCP | 10.10.20.1 | 10.10.30.10 |
| SRV1 | 30 | 10.10.30.10/26 static | 10.10.30.1 | 127.0.0.1 |
| PC4 | 40 | DHCP (10.20.40.11–254) | 10.20.40.1 | 10.10.30.10 |

## IPv6

| Device | Interface | IPv6 address | Link-local |
|--------|-----------|--------------|------------|
| ISP | G0/0 | 2001:db8:acad:f::1/64 | FE80::99 |
| ISP | Lo0 | 2001:db8:ffff::1/128 | |
| R1 | G0/0 | 2001:db8:acad:f::2/64 | FE80::1 |
| R1 | G0/2 | 2001:db8:acad:12::1/64 | FE80::1 |
| R2 | G0/2 | 2001:db8:acad:12::2/64 | FE80::2 |
| R2 | G0/1.40 | 2001:db8:acad:40::1/64 | FE80::2 |
| PC4 | — | SLAAC 2001:db8:acad:40::/64 | auto |

IPv6 routing:
- R2: `ipv6 route ::/0 2001:db8:acad:12::1`
- R1: `ipv6 route ::/0 2001:db8:acad:f::1` and `ipv6 route 2001:db8:acad:40::/64 2001:db8:acad:12::2`
- ISP: `ipv6 route 2001:db8:acad::/48 2001:db8:acad:f::2` (summary to customer)

## DHCP scopes

| Pool | Server | Network | Excluded | Default router | DNS | Domain |
|------|--------|---------|----------|----------------|-----|--------|
| HQ-SALES | R1 | 10.10.10.0/24 | .1–.10 | 10.10.10.1 | 10.10.30.10 | acme.lab |
| HQ-ENG | R1 | 10.10.20.0/24 | .1–.10 | 10.10.20.1 | 10.10.30.10 | acme.lab |
| BR-USERS | R2 | 10.20.40.0/24 | .1–.10 | 10.20.40.1 | 10.10.30.10 | acme.lab |

## NAT

| Type | Inside local | Inside global |
|------|-------------|---------------|
| PAT (overload) | 10.0.0.0/8 (ACL `NAT_INSIDE`) | 203.0.113.2 (G0/0) |
| Static | 10.10.30.10 | 198.51.100.2 |

Public block 198.51.100.0/29 is assigned to Acme; ISP routes it to 203.0.113.2.

## Subnet summary (VLSM)

```
10.0.0.0/30     R1–SW1          (2 hosts)
10.0.0.4/30     R1–R2 WAN       (2 hosts)
10.10.10.0/24   HQ SALES        (254)
10.10.20.0/24   HQ ENGINEERING  (254)
10.10.30.0/26   HQ SERVERS      (62)
10.10.99.0/28   HQ MGMT         (14)
10.20.40.0/24   BR USERS        (254)
10.20.99.0/28   BR MGMT         (14)
```
Summarisation exercise: HQ = 10.10.0.0/16, branch = 10.20.0.0/16.
