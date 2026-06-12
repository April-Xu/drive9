# Drive9 Pricing Page Review

This folder contains the live static-page draft for the Drive9 pricing and billing experience.

Primary page:

- `pricing.html`

Supporting files:

- `styles.css`
- `faq.html`
- `favicon.svg`
- `tidb-logo.svg`
- `serve.py`
- `vercel.json`

## Local preview

```bash
cd site-live
python3 serve.py 8943
```

Then open:

```text
http://localhost:8943/pricing
```

## How to comment

Use GitHub PR inline comments for line-level feedback on copy, numbers, calculator behavior, layout, and FAQ wording.

Suggested prefixes:

- `COPY`: wording, tone, or positioning feedback.
- `PRICING`: plan names, included quotas, or rate questions.
- `BILLING`: billing identity, invoice, cap, or TiDB Cloud console questions.
- `UX`: layout, hierarchy, mobile, interaction, or estimator behavior.
- `DATA`: numbers that need source confirmation.
- `LEGAL`: claims that need policy, finance, or compliance review.

## Review focus

Please review these areas first:

1. Pricing tier names and customer-facing positioning.
2. Included allowances and overage rates.
3. Whether "operations" is understandable without exposing RU.
4. Anonymous tier claim flow and no-surprise-bill language.
5. Estimator assumptions, especially `OPS_PER_TASK`.
6. FAQ billing answers and TiDB Cloud account wording.
7. Mobile layout and table readability.

## Open questions

| ID | Question | Suggested owner |
|---|---|---|
| P1 | Are the included monthly quotas correct for GA preview? | PM + Finance |
| P2 | Should operations be priced as plain "operations" or shown as TiDB Cloud RU behind the scenes? | PM + Engineering |
| P3 | Is `$0.025 / GB` correct for large-file storage pass-through? | Engineering + Finance |
| P4 | Is `$0.09 / GB out` the right public egress number? | Engineering + Finance |
| P5 | Is `OPS_PER_TASK = 1700` a defensible estimator default? | Engineering |
| P6 | Can an anonymous file system be claimed into a TiDB Cloud account with data carry-over? | Engineering |
| P7 | Should this static page deploy from this folder or merge into the existing `site/` directory? | Engineering |
