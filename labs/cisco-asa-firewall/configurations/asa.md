# Configuration examples

These are separate excerpts for an isolated lab. They are incomplete and should be reviewed against the device model and active policy before use. No complete running configuration was supplied as text.

## Reconstructed ASA interfaces and routing

The addresses and security levels come from the report. The [ASA route table](../evidence/asa-routes.png) confirms the interface names and next hop. These commands reconstruct the intended state.

```text
interface GigabitEthernet1/1
 nameif inside
 security-level 100
 ip address 192.168.10.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet1/2
 nameif outside
 security-level 0
 ip address 20.1.1.1 255.255.255.252
 no shutdown
exit
route outside 0.0.0.0 0.0.0.0 20.1.1.2
```

On the 2911, the [captured command](../evidence/router-routes.png) was `ip route 0.0.0.0 0.0.0.0 20.1.1.1`. Check both route tables before testing the firewall.

## Reconstructed inspection example

The report identifies ICMP inspection as the change. The policy commands are outside the screenshots. This example assumes the standard global policy and inspection class already exist and are active. Check the applied policy before changing it. [Cisco ICMP inspection guidance](https://www.cisco.com/c/en/us/td/docs/security/asa/asa923/configuration/general/asa-923-general-config/admin-trouble.html)

```text
policy-map global_policy
 class inspection_default
  inspect icmp
```

## Captured outside rule

The [ASA transcript](../evidence/inbound-acl.png) shows these two commands. The first adds a permit for PC0's lease. The second binds the list inbound on the outside interface. An earlier entry for 192.168.10.10 remained in the list.

```text
access-list outside-in extended permit ip host 30.1.1.2 host 192.168.10.11
access-group outside-in in interface outside
```

Check `show access-list` before and after testing. Record counter changes for the exact entry. The broad permit is included for historical context. See the [proposed narrower policy](../docs/security.md) for a separate follow-up experiment.
