# Delivery contexts

Read when writing an HLD or proposal, estimating, or choosing cloud and recovery options.

## HLD skeleton

1. Executive summary
2. System overview
3. Components
4. Integration points
5. Technology stack
6. Deployment
7. Security
8. Performance
9. Risks, assumptions, and what is out of scope

Break it into work packages small enough to estimate. Honest risks beat an optimistic bid that fails in delivery.

## Estimation

- Three-point: E = (O + 4M + P) / 6, σ = (P - O) / 6. Quote E ± 2σ, never a single number.
- Scale from a similar past project when data exists. Estimate independently before discussing, so nobody anchors the group.
- Write the assumptions and the change process into the estimate.

| Pricing | Gains | Costs |
| --- | --- | --- |
| Fixed price | the client has certainty | the vendor carries the risk; scope must be airtight |
| Time and materials | flexible scope | the client carries the budget risk |
| Hybrid | fixed core, flexible changes | the boundary needs a clear definition |

## Recovery options

| Option | Typical recovery | Cost |
| --- | --- | --- |
| Backup and restore | hours | lowest |
| Pilot light | tens of minutes | low |
| Warm standby | minutes | medium |
| Active-active, multi-region | near zero | highest, plus data-conflict handling |

Take RTO and RPO from the business first, then pick the cheapest row that meets them.

## Cloud choices

| Choice | Gains | Costs |
| --- | --- | --- |
| Managed service over self-run | less to operate | less control, vendor coupling |
| Serverless | pay per use, scales to zero | cold starts, execution limits |
| Containers | portable, steady performance | a platform to operate |
| Hybrid | regulated data stays local | two environments and the link between them |
| Multi-cloud | bargaining power | duplicated skills and tooling |

Define infrastructure as code, grant least privilege, encrypt in transit and at rest, and tag resources for cost. Moving a system to the cloud unchanged forfeits most of the value.

For legacy replacement, prefer gradual migration over a single cutover: it delivers value earlier and can be reversed.
