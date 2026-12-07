# Break/Fix Tickets

Ask a partner to apply one fault (or apply it yourself and wait a day). Diagnose with
`show` commands only, then fix. Faults and solutions are hidden in the collapsible blocks.

| # | Ticket (symptom) |
|---|------------------|
| 1 | "PC1 and PC2 suddenly can't reach anything off-VLAN." |
| 2 | "SW2 Po1 shows only one active link." |
| 3 | "Branch users can reach HQ but not the Internet." |
| 4 | "New hires in Sales are not getting IP addresses." |
| 5 | "R1 and R2 OSPF neighbourship is stuck / missing." |
| 6 | "Engineers can no longer SSH into SW3." |
| 7 | "A user plugged in a small switch and their port went dead." |
| 8 | "Internet works from HQ but the public web server is unreachable from outside." |
| 9 | "Branch PCs got an address but can't ping their gateway." |
| 10 | "Log timestamps differ between devices." |
| 11 | "SW1 is no longer the root bridge for VLAN 20." |
| 12 | "After enabling a security feature, every PC in VLAN 10 lost connectivity." |

<details><summary>Solutions (spoilers)</summary>

1. `shutdown` on SW1 Po1, or VLAN 10/20 removed from allowed list → `show interfaces trunk`.
2. Speed/duplex or allowed-VLAN mismatch on one member → `show etherchannel summary` (s = suspended).
3. `no default-information originate` on R1, or NAT ACL missing 10.20.0.0 → `show ip route` on R2, `show ip nat translations`.
4. `ip helper-address` removed on SW1 Vlan10, or DHCP snooping option 82 left on → `debug ip dhcp server packet`, `show ip dhcp snooping statistics`.
5. Mismatched hello/dead timer, area, or network type / wrong wildcard → `show ip ospf interface g0/2`.
6. `MGMT_ONLY` ACL edited, or `transport input telnet` → `show access-lists`, `show line vty 0`.
7. BPDU Guard err-disabled the port → `show interfaces status err-disabled`; `shut`/`no shut` (consider `errdisable recovery`).
8. `ip nat outside` missing on G0/0, static NAT removed, or ISP route to 198.51.100.0/29 missing.
9. Wrong `encapsulation dot1Q` VLAN on R2 subinterface or VLAN not allowed on SW4 trunk.
10. `ntp server` wrong or ACL blocking UDP 123 → `show ntp associations`.
11. Someone set `spanning-tree vlan 20 priority 0` on SW3 → `show spanning-tree vlan 20`; consider root guard.
12. DAI enabled before DHCP snooping bindings existed, or uplink not `ip arp inspection trust` → `show ip arp inspection statistics`.
</details>
