# Drive9 Billing and Pricing Co-creation Draft

Status: Draft for comments  
Source draft: `/Users/miaojunxu/Downloads/drive9/Drive9_Billing_PRD_v0.1.md`  
Audience: PM, Engineering, GTM, TiDB Cloud billing stakeholders  
Target decision window: June-July 2026

## How to review

This document is optimized for GitHub PR review comments.

Use inline comments for specific wording, table values, or assumptions. Use top-level PR comments for cross-cutting strategy feedback. Prefix comments with one of:

- `DECISION`: a choice that needs an owner and deadline.
- `RISK`: a launch or margin risk that is missing or understated.
- `DATA`: a metric, benchmark, or source that should be added.
- `COPY`: wording or positioning feedback.
- `FOLLOWUP`: work that should become an issue after the pricing direction is accepted.

## Review goals

1. Align on whether Plan A is the right default path for GA billing.
2. Separate what can be validated during free POC from what must be billing-grade before GA.
3. Confirm whether TiDB Cloud account binding is the core dependency for billing identity.
4. Decide what customer-facing calculator or usage report should ship first.
5. Turn open questions into GitHub issues with clear owners.

## Decision board

| ID | Question | Current proposal | Owner | Needed by |
|---|---|---|---|---|
| D1 | Should Drive9 reuse TiDB Starter billing as the default monetization path? | Yes. Expose the TiDB Serverless cluster and reuse native RU/storage billing. | PM + TiDB Cloud | Mid Jun |
| D2 | Should there be a paid self-serve Team tier at GA? | No. Self-serve is pay-as-you-go overage on Agentic; Enterprise is negotiated. | PM + GTM | Mid Jun |
| D3 | What is the large-file threshold for S3 metering? | Defer to storage spec; must be named before calculator ships. | Eng | Jun 20 |
| D4 | Can POC usage reports rely on storage-real plus ops-estimated data? | Yes for POC only; not acceptable for GA billing. | PM + Eng | Jun 16 |
| D5 | Is tenant-to-account binding the GA billing gate? | Yes. Anonymous tenant creation breaks the billable identity chain. | Eng + TiDB Cloud | End Jun |
| D6 | Should new customers claim their own TiDB Cloud cluster from day one? | Yes. Avoids migration debt for post-POC customers. | Eng | End Jul |
| D7 | What should collaborators review first? | Metering gaps, billable identity, and customer-facing packaging. | All reviewers | This PR |

## Comment map

Comment on these sections first if review time is limited:

- `Plan A decision`: business model and product packaging.
- `Metering model`: what is real, estimated, or missing.
- `GA blockers`: tenant identity and migration from drive9-dev.
- `Demo plan`: weekly usage report and pricing calculator.
- `Risks`: launch blockers and margin risks.

## Plan A decision

Plan A monetizes Drive9 by reusing TiDB Starter pricing and billing, with only large-file S3 metering added on top.

- Each tenant maps to one TiDB Serverless cluster.
- The cluster is visible to the user for data sovereignty, compliance, and AI infrastructure positioning.
- Billing reuses the TiDB Cloud console.
- A `File Systems` entry point should sit parallel to `Databases`.
- POC remains free.
- Internal metering starts now.
- GA billing targets the end of Q3 2026.

### Why this path

Drive9 is not trying to invent a separate billing system for the first GA. The product already depends on TiDB Serverless economics for RU and storage. Reusing TiDB Cloud billing reduces launch scope and makes customer ownership clearer.

### Review prompts

- Does exposing the cluster strengthen or weaken the product story for AI agents?
- Is TiDB Cloud console reuse enough for the first GA experience?
- What must be true before GTM can explain Drive9 as a TiDB Cloud file-system object?

## Pricing model

The proposal separates metering from tiers. Metering should be continuous and accurate. Tiers should guide customer behavior.

### Metering dimensions

| Dimension | What we measure | Source | Review status |
|---|---|---|---|
| Storage | Row and columnar GB | TiDB native storage billing | Needs confirmation |
| Operations | RU | TiDB native RU | Needs customer-facing wording |
| Large file storage | S3 bytes | Drive9 metering | Needs implementation detail |
| Large file egress | S3 egress bytes | Drive9 metering | Needs implementation detail |

Inbound traffic should be free. Outbound large-file traffic should be S3 pass-through.

### Tier proposal

| | Agentic self-serve | Enterprise |
|---|---|---|
| Target | Acquisition funnel | Kimi, Yanchuang-scale customers |
| File systems | 5 | Custom |
| Free quota | 50M RU, 5 GB row storage, 5 GB columnar storage, 10 GB large-file storage | Negotiated |
| Overage | TiDB Starter pay-as-you-go plus S3 pass-through | Committed use, discounts, compliance terms |
| Monthly price | 0 USD plus usage | Negotiated |

### No middle Team tier for Plan A

In this proposal, paid self-serve is not a separate fixed-price tier. It is pay-as-you-go overage on Agentic. A fixed-price Team tier belongs to a possible Plan B SaaS subscription model and should stay parked unless GTM needs it.

### Review prompts

- Is the lack of a Team tier easier or harder to sell?
- Should the Agentic tier show an explicit usage cap, a soft limit, or pure overage?
- Should Enterprise start from a committed minimum or remain custom-only?

## Cost baseline

TiDB Serverless is usage-based. There is no cluster fixed fee in the current model.

| Item | Price | Free quota per cluster |
|---|---|---|
| RU | 0.10 USD per 1M RU | 50M per month |
| Row storage | 0.20 USD per GB-month | 5 GB |
| Columnar storage | 0.05 USD per GB-month | 5 GB |
| Large file storage | S3 pass-through | 10 GB included |

Benchmark-based cost estimate:

| Profile | Tasks per day | Estimated RU per month | Estimated TiDB cost per month |
|---|---:|---:|---:|
| Light | 5 | 250K | 0 USD in free tier |
| Active | 20 | 1M | About 0.10 USD |
| Heavy | 50 | 2.5M | About 0.25 USD |

Key assumption: RU cost is small compared with potential large-file storage and egress risk. Temp, build, and `.git` operations route through the local overlay and should not hit TiDB.

### Review prompts

- Are these RU estimates still valid for current Drive9 behavior?
- Which benchmark report line items should be cited directly?
- Is 10 GB included large-file storage enough for self-serve onboarding?

## Metering model

### Required events

| Event | Trigger | Required fields | Priority |
|---|---|---|---|
| File-system create | Provisioning | tenant_id, cluster_id, region, timestamp | P0 |
| File-system delete | Teardown | tenant_id, cluster_id, timestamp | P0 |
| Small-file write | PUT below threshold | tenant_id, bytes, timestamp | P0 |
| Large-file write | PUT at or above threshold | tenant_id, bytes, s3_key, timestamp | P0 |
| Large-file read | GET at or above threshold | tenant_id, bytes, timestamp | P0 |
| Storage snapshot | Daily cron | tenant_id, row_gb, columnar_gb, timestamp | P0 |
| Search operation | FTS or vector query | tenant_id, query_type, timestamp | P1 |

Large-file threshold must come from the Drive9 storage spec. Small files map to TiDB and RU. Large files map to S3 bytes and egress.

### Current data inventory

| Data needed | Current source | Current state | GA requirement |
|---|---|---|---|
| File systems per tenant | Control-plane metadata DB | Available | Confirm query and ownership |
| Storage per tenant | Quota store `storage_bytes` | Available | Convert to daily GB-month snapshots |
| Operation count per tenant | FUSE metrics | Missing tenant dimension | Add metering events or tenant label |
| Large-file bytes written per tenant | FUSE/S3 byte metrics | Missing tenant dimension | Add tenant-aware events |
| Egress bytes per tenant | `fuse_remote_operation_bytes_total` | Missing tenant dimension | Add tenant-aware events |

Operational Prometheus metrics are not billing-grade because they lack tenant labels, have retention limits, and may be downsampled. Storage quota is the only dimension that is already per-tenant.

### POC workaround

For free POC, storage can be real and operations/egress can be estimated. Record the mapping between customer and `tenant_id` when handing out access. This only recovers storage attribution. Operations and egress remain unattributable until tenant-aware metering lands.

### Review prompts

- Should Drive9 emit a billing event stream instead of relying on Prometheus labels?
- Where should monthly aggregation live?
- What is the minimum event schema that Billing can accept?

## GA blockers

### Blocker 1: Billable identity binding

The current solo CLI flow uses a shared server with anonymous tenant creation. A tenant is not tied to a payment method or TiDB Cloud account. The billing chain is incomplete:

```text
usage -> tenant_id -> unknown billable customer
```

GA billing needs a claim flow or bring-your-own TiDB Cloud account flow:

```text
usage -> tenant_id -> TiDB Cloud account -> payment method
```

### Blocker 2: Migration from drive9-dev

Current POC tenant data lives in `drive9-dev`. Before GA billing, customers need to move to their own TiDB Cloud tenants without downtime or reclone. If this is not ready by August, the end-of-Q3 billing target is at risk.

### Proposed direction

Make Drive9 a first-class file-system object in TiDB Cloud. New file systems are lifecycle-bound to a TiDB Cloud cluster from day one. This inherits billing identity, RU/storage metering, console reuse, and compliance posture. Drive9 still owns large-file S3 storage and egress metering.

### Review prompts

- Is `tidbcloud fs` the right product boundary?
- Can existing POC customers migrate invisibly?
- What is the fallback if migration is not ready by August?

## Milestone proposal

| Milestone | Owner | Target |
|---|---|---|
| Add tenant-dimension metering for ops and egress | Engineering | End Jun |
| Confirm large-file threshold | Engineering | Jun 20 |
| First weekly usage report for Kimi and Yanchuang | PM + Engineering | Jun 16 |
| Confirm drive9-dev to TiDB Cloud migration path | PM + Engineering | This week |
| Billable identity binding | Engineering + TiDB Cloud | End Jul |
| CLI tenant claims own cluster | Engineering | End Jul |
| Pricing validation with 6-8 weeks of data | PM | End Jul |
| Usage dashboard v1 | Engineering | End Jul |
| File Systems entry point in console | TiDB Cloud | Aug |
| GA billing live | Engineering + TiDB Cloud | End Sep |

## Demo plan

### Demo 1: Weekly usage report

Purpose: Build pricing awareness during free POC without enforcement.

Inputs:

- File systems used.
- Real storage GB.
- Estimated operations.
- Estimated large-file GB and egress.
- Estimated monthly cost.

Output: PDF or Sheet, clearly marking real versus estimated fields.

### Demo 2: Pricing calculator

Purpose: Let customers estimate monthly cost before paid conversion.

Inputs:

- Agents.
- Tasks per day.
- Repository GB.
- Large-file GB.
- Expected egress.

Output: Estimated monthly cost under Agentic and Enterprise assumptions.

### Demo 3: Usage dashboard v1

Purpose: Validate pricing with real usage before GA.

Initial audience: internal team.  
Future audience: customers after billing identity is solved.

### Demo 4: POC-to-paid upgrade mock

Purpose: Show the journey from free POC to paid usage.

Flow:

1. Usage alert.
2. Plan comparison.
3. Cluster claim or account binding.
4. Payment method confirmation.
5. Billing start confirmation.

## Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Data migration is not ready before GA | High; blocks launch | Confirm migration path now and create fallback plan |
| Tenant identity binding stays unresolved | High; cannot bill safely | Make TiDB Cloud account binding a P0 dependency |
| Large-file egress is not metered | Medium to high; heavy users may create loss | Ship S3 egress events before paid conversion |
| Kimi/Yanchuang active ratio is higher than benchmark assumptions | Medium; margin model may be wrong | Review usage after 4 weeks |
| Team tier is needed for GTM despite Plan A | Medium; packaging confusion | Decide D2 before calculator ships |
| RU-v2 changes cost model | Low; expected to be no worse than v1 | Revisit post-GA |

## This-week action list

| Action | Owner | Output |
|---|---|---|
| Confirm drive9-dev to TiDB Cloud migration path | Todd + Fang Fang | Decision note or GitHub issue |
| Align with Liya on Enterprise terms and console scope | Todd + Liya | Pricing assumptions and owner list |
| Define P0 metering event schema | Engineering | Issue and implementation plan |
| Produce first weekly usage report | PM + Engineering | Report for Kimi and Yanchuang |
| Build pricing calculator demo | PM | Static page, Notion, or lightweight app |
| Confirm local overlay coverage for cache/tmp/build/.git | Engineering | Benchmark note or issue |

## Proposed GitHub issues after review

1. `billing: add tenant-aware metering events for Drive9 operations`
2. `billing: record large-file storage and egress by tenant`
3. `billing: design tenant claim flow for TiDB Cloud account binding`
4. `billing: plan drive9-dev to TiDB Cloud tenant migration`
5. `docs: publish weekly POC usage report template`
6. `site: build Drive9 pricing calculator demo`
7. `product: define File Systems entry point in TiDB Cloud console`

## Appendix: benchmark summary

| Scenario | Native | FUSE | Ratio | TiDB impact |
|---|---:|---:|---:|---|
| Clone plus build | 20.7s | 25.4s | 1.23x | Low; build is local |
| Agent search | 0.06s | 1.42s | 23.5x | Hits TiDB RU |
| Read context | 0.05s | 1.78s | 34.1x | Hits TiDB RU |
| Edit plus commit | 0.43s | 3.89s | 9.0x | Overlay plus metadata |
| Temp churn 10K | 0.56s | 8.3s | 14.9x | Local only; no TiDB cost |

References to confirm during review:

- `docs/TENANT_PROVISIONING_DESIGN.md`
- `docs/design/git-fast-clone-workspace.md`
- `docs/design/fuse-durability-policy.md`
- Drive9 Agent Workload Benchmark, June 2026
- Pricing Strategy Proposal
- Billing Sync recording, 2026-06-08
