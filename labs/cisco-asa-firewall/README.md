# Cisco ASA firewall | Stateful ICMP and inbound access

I built a routed network in Cisco Packet Tracer to answer a practical question. **Can a workstation receive ping replies without letting a server initiate a ping back?** On a Cisco ASA 5506-X, enabling Internet Control Message Protocol (ICMP) inspection changed PC0's result from **0/4 to 4/4 replies**. Server0 still received **0/4** until I applied an outside access control list (ACL) that included PC0's actual address.

[Topology](docs/topology.md) · [Five recorded tests](results/connectivity-tests.md) · [Configuration examples](configurations/asa.md) · [Security analysis](docs/security.md)

## My contribution

I configured VLAN 10, routed firewall interfaces and static routes in a course lab. I checked the clients' Dynamic Host Configuration Protocol (DHCP) leases, tested both directions and compared the ASA rule counters with the ping results. The course supplied the scenario. The diagram, configuration examples and follow-up test plan were prepared for this portfolio.

## Network path

```mermaid
flowchart LR
    PC0["PC0<br/>192.168.10.11/24"] --- SW["Catalyst 3560-24PS<br/>VLAN 10"]
    PC1["PC1<br/>192.168.10.12/24"] --- SW
    SW ---|"Gi0/1 to Gi1/1"| ASA["ASA 5506-X<br/>inside 192.168.10.1/24<br/>outside 20.1.1.1/30"]
    ASA ---|"Gi1/2 to Gi0/0"| R["Cisco 2911<br/>Gi0/0 20.1.1.2/30<br/>Gi0/1 30.1.1.1/24"]
    R ---|"Gi0/1 to Fa0"| S["Server0<br/>30.1.1.2/24"]
```

The [original topology](evidence/topology.png) shows five active links. The [switch output](evidence/vlan-10.png) confirms three VLAN 10 ports. Both PCs used the ASA inside interface as their gateway. The router connected the firewall to the server subnet.

## What changed

| Stage | PC0 to Server0 | Server0 to PC0 |
| --- | --- | --- |
| Baseline | [0/4 replies](evidence/baseline-outbound.png) | [0/4 replies](evidence/baseline-inbound.png) |
| ICMP inspection | [4/4 replies](evidence/inspection-outbound.png) | [0/4 replies](evidence/inspection-inbound.png) |
| Outside ACL applied | No capture | [4/4 replies](evidence/acl-ping.png) |

The key troubleshooting step was checking [PC0's lease](evidence/pc0-lease.png). The [ACL output](evidence/inbound-acl.png) showed an earlier permit for `192.168.10.10` and a second for PC0 at `192.168.10.11`. Both entries showed four hits. The earlier address was still in the DHCP pool, so retaining that permit could expose another client.

## Reproduce the checks

Use an isolated Packet Tracer topology with a 5506-X, 3560-24PS, 2911, two PCs and a server. Follow the [address plan](docs/topology.md), verify the gateways and routes, then run the [test sequence](results/connectivity-tests.md) from the endpoint command prompts. Review the [ASA examples](configurations/asa.md) before applying policy changes. Use a fresh copy for each trial and close it without saving to reset the lab.

The supplied Packet Tracer file is held privately pending redistribution permission. The results here come from original captures. This review used static checks and did not rerun the simulation. The [security notes](docs/security.md) discuss the broad protocol permit, reciprocal default routes and missing NAT evidence.
