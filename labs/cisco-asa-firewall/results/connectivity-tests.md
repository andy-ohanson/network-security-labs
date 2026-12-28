# Connectivity tests

## Historical Packet Tracer results

Each captured test sent four ICMP echo requests. The stage labels come from the report. The linked command output establishes the destination and reply count. The two captures with earlier statistics were cropped to the relevant run.

| Stage | Origin | Destination | Sent | Replies | Loss | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Baseline | PC0 | 30.1.1.2 | 4 | 0 | 100% | [Four timeouts](../evidence/baseline-outbound.png) |
| Baseline | Server0 | 192.168.10.11 | 4 | 0 | 100% | [Four timeouts](../evidence/baseline-inbound.png) |
| ICMP inspection | PC0 | 30.1.1.2 | 4 | 4 | 0% | [Four replies](../evidence/inspection-outbound.png) |
| ICMP inspection | Server0 | 192.168.10.11 | 4 | 0 | 100% | [Four timeouts](../evidence/inspection-inbound.png) |
| Outside ACL | Server0 | 192.168.10.11 | 4 | 4 | 0% | [Four replies](../evidence/acl-ping.png) |

The [ACL output](../evidence/inbound-acl.png) shows four hits on the .11 entry and four on the earlier .10 entry. Only .11 is documented as PC0's lease. No outbound result was captured after the ACL change. No PC1 connectivity test was supplied.

## Reproduction plan

Start with the [documented topology](../docs/topology.md) in an isolated simulation. Check `show vlan brief` on the switch, `show route` on the ASA and `show ip route` on the router. Check both client leases before each stage. The original lab used PC0 at .11. Record any changed addresses and adjust the test targets accordingly.

1. Establish a baseline without ICMP inspection or an outside permit for PC0. Run `ping 30.1.1.2` from PC0 and `ping 192.168.10.11` from Server0.
2. Enable ICMP inspection in the active policy and repeat both pings. Expect the permitted inside request to receive replies while the new outside request still times out.
3. In a disposable copy, apply the [documented host permit](../configurations/asa.md#captured-outside-rule). Check counters before and after testing. Repeat both directions and record the previously missing outbound result.
4. Compare the packet counts with the historical table. Keep new captures separate and discard the test copy after the experiment.

## Proposed follow-up tests

These checks have no recorded outcomes. Use a clean test copy with only the [narrower rule](../docs/security.md#scope-of-the-outside-rule) and a known working test service for the TCP control.

| Test | Expected behavior | Verification |
| --- | --- | --- |
| Server0 pings PC0 | Echo requests permitted | Compare replies and the ICMP rule counter |
| Server0 pings PC1 | No matching outside permit | Check the current lease and simulator drop reason |
| Server0 initiates TCP to PC0 | The echo-only rule does not match | Compare the packet decision with the known working control |

## Evidence handling

Eight excerpts came from the portfolio ZIP. Four additional crops show leases and route tables from report pages 3 and 4. Cropping removed personal details, MAC addresses, desktop elements and unrelated output. The supplied packet file was inventoried privately. Its saved configuration and the proposed tests were not independently simulated.
