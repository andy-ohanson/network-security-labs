# Security analysis

## Reply traffic and new connections

The inside interface had security level 100 and the outside interface had level 0. With the lab's default policy, the higher-security side could initiate traffic toward the lower-security side. A new request in the reverse direction needed permission. ICMP inspection tracked permitted echo requests and allowed corresponding replies. The two directional tests show why the initiator matters. [Cisco guidance on ping through an ASA](https://www.cisco.com/c/en/us/td/docs/security/asa/asa923/configuration/general/asa-923-general-config/admin-trouble.html)

The baseline timeouts alone cannot identify the drop point. The change in replies after inspection supports the report's explanation. No packet trace or inspection-policy output was captured.

## Scope of the outside rule

The [ACL capture](../evidence/inbound-acl.png) shows `permit ip` for two destinations. The source and destination are specific, but the protocol match includes TCP and UDP as well as ICMP. The successful ping establishes ICMP reachability only. The counters are cumulative and cannot identify the traffic behind each hit. [Cisco extended ACL reference](https://www.cisco.com/c/en/us/td/docs/security/asa/asa923/configuration/firewall/asa-923-firewall-config/access-acls.html)

**Proposed improvement.** If the only requirement is a server-initiated ping, review and remove the obsolete .10 entry and replace the broad .11 permit with an ICMP echo rule. Appending a narrower rule after an existing broad permit would leave the wider access in effect. Use a stable address assignment for the intended host and retest after lease changes. This proposal was not tested.

```text
access-list outside-in extended permit icmp host 30.1.1.2 host 192.168.10.11 echo
```

## Routing and translation

The two default routes point at each other. The connected subnets provide a path for the lab traffic, but an unknown destination could loop until its time to live expires. A more specific return route for 192.168.10.0/24 on the router would limit the scope of the forwarding decision. This was not part of the recorded tests.

The report contains no network address translation (NAT) rules, translation table or packet capture. The successful ping to the inside address does not establish whether NAT was configured. The [address plan](topology.md) describes the routed path only.
