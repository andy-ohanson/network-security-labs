# Topology and addressing

The [Packet Tracer view](../evidence/topology.png) shows PC0 and PC1 connected to the switch, then ASA1, Router0 and Server0. The report uses Server0 for the device called Server1 in the course scenario.

| Segment | Device and interface | IPv4 address | Role |
| --- | --- | --- | --- |
| VLAN 10 | PC0 FastEthernet0 | 192.168.10.11/24 | DHCP, gateway 192.168.10.1 |
| VLAN 10 | PC1 FastEthernet0 | 192.168.10.12/24 | DHCP, gateway 192.168.10.1 |
| VLAN 10 | ASA1 GigabitEthernet1/1 | 192.168.10.1/24 | Inside, security level 100 |
| Transit | ASA1 GigabitEthernet1/2 | 20.1.1.1/30 | Outside, security level 0 |
| Transit | Router0 GigabitEthernet0/0 | 20.1.1.2/30 | Next hop for ASA1 |
| Server network | Router0 GigabitEthernet0/1 | 30.1.1.1/24 | Server gateway |
| Server network | Server0 FastEthernet0 | 30.1.1.2/24 | Gateway 30.1.1.1 |

The [PC0](../evidence/pc0-lease.png) and [PC1](../evidence/pc1-lease.png) summaries show the assigned addresses and gateways. Both leases fit the reported pool from 192.168.10.10 to 192.168.10.20. The captures do not show the DHCP server configuration.

The [VLAN table](../evidence/vlan-10.png) lists Fa0/1, Fa0/2 and Gi0/1 as active members of VLAN 10. The diagram uses the two FastEthernet ports for the clients and Gi0/1 for the uplink. The capture does not establish which PC used which FastEthernet port.

## Interface names and routes

The ASA uses routed physical interfaces. The report abbreviates GigabitEthernet as Gi, while the switch prints Gig. The 5506-X uses Gi1/1 and Gi1/2 here. The 2911 uses Gi0/0 and Gi0/1. Confirm the device and port before entering a command.

- **ASA1** sends traffic for the server subnet to its default next hop, 20.1.1.2. The [ASA route table](../evidence/asa-routes.png) also lists an unexpected connected 20.0.0.0/30 on the outside interface alongside 20.1.1.0/30. The report does not explain this entry. It is excluded from the reconstruction.
- **Router0** has connected routes to 20.1.1.0/30 and 30.1.1.0/24. Its default route sends traffic for the inside LAN to 20.1.1.1. The [router capture](../evidence/router-routes.png) shows the static route command and its resulting table.
- **Troubleshooting** involved running `show ip route` at `Router(config)#`, where the simulator rejected it. After `end` returned the session to `Router#`, the same command displayed the routes. The ASA uses `show route`.

The lab transit and server addresses are outside private IPv4 space. Keep them isolated from real networks.
