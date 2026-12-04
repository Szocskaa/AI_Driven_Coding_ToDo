---
title: "Pricing: Notes & Todos"
template: pricing
version: 1.2.0
agents: [bmad-founder-agent-advisor]
status: draft
created: "2026-12-04"
updated: "2026-12-04"
---

# Pricing: Notes & Todos

A thought exercise: what we would charge if the app were a real product. Nothing is sold today. All prices are in USD; VAT and sales tax are questions for an accountant.

## Price

**Proposal, not yet decided by the team:** one plan.

| Plan | What you get | Price |
|---|---|---|
| Free | Notes, todos, due dates, trash, archive (works without AI) | $0 |
| Pro | Smart add, brain dump, voice input | **$3 per month**, or **$24 per year** |

## Buyer and value

- **Buyer = user:** a student or young professional who keeps a todo list, and wants to add things fast by typing or speaking one sentence, in English or Hungarian.
- **Value:** quicker capture. "Shopping tomorrow 4pm" becomes a todo with a date in one step, and a spoken brain dump becomes several todos. *Open question:* how many minutes a week this saves; we have not measured it.
- **What they use today, and what it costs** (third-party price pages, checked Dec 2026):

| Alternative | Price | Note |
|---|---|---|
| Todoist Pro | $5/month billed yearly ($60/year), $7 monthly | Has natural-language dates ([costbench](https://costbench.com/software/project-management/todoist/), [ellieplanner](https://ellieplanner.com/productivity-copilot/todoist-pricing)) |
| TickTick Premium | $49.99/year (~$4.17/month) | Was $35.99; 25% student discount ([techpresso](https://academy.techpresso.co/reviews/is-ticktick-worth-it), [vyneron](https://vyneron.com/en/blog/ticktick-pricing-2026)) |
| Notion Plus | $10/member/month yearly, $12 monthly | Full AI only on Business, $20–24 ([enrichlabs](https://www.enrichlabs.ai/blog/notion-pricing), [rock.so](https://www.rock.so/blog/notion-pricing)) |
| Paper, phone notes, free tiers | $0 | The most common alternative |

These sources are blogs, not the vendors' own pages: check the vendor page before quoting.

**Why below them:** our app has no phone app, no sync between devices and no sharing. It must be cheaper than tools that do all that. The AI and the Hungarian voice input are the reason to pay at all.

## Value metric

Flat price per user. AI cost per user is so small (see Unit economics) that charging per AI call would only make the bill harder to predict.

## Evidence customers will pay

None yet. No one has paid, pre-ordered or been offered a price. The only evidence is what people pay competitors (table above). The next step is to ask (see Testing).

## First customers

Friends who already use the app. Offer: free until the end of the course, then $24/year. *Open question:* what they give back during the free period (feedback, a short interview).

## Unit economics

**Cost to serve, AI only** (measured; every call priced as the most expensive kind, a brain dump at $0.000327):

| User type | AI calls / month | AI cost / month |
|---|---:|---:|
| Light | 30 | $0.0098 |
| Normal | 150 | $0.0491 |
| Heavy | 600 | $0.1964 |

**Gross margin before hosting and payment fees** (working: (price − AI cost) ÷ price):
- At $3/month: light 99.7%, normal 98.4%, heavy 93.5% ((3 − 0.1964) ÷ 3).
- At $24/year = $2/month: heavy user 90.2% ((2 − 0.1964) ÷ 2).

**Missing, so no LTV or payback yet:**
- **Hosting:** $0 today because the app is local. A sold version with sync or a phone app needs a server; cost unknown.
- **Payment fees:** a fixed fee per charge hurts small monthly payments most. This is one reason to prefer yearly billing. Check the provider's current rates.
- **Cost to win a customer (CAC)** and **monthly churn:** unknown until people actually pay.

**Simple revenue estimate** (working: users × price × 12):

| Paying users | At $3/month | At $24/year |
|---:|---:|---:|
| 20 (friends) | $720/year | $480/year |
| 100 | $3,600/year | $2,400/year |
| 500 | $18,000/year | $12,000/year |

Even 500 paying users would not pay a salary. As it stands (local, no sync), this is a side project, not a business.

## Testing and changing the price

- **Test (by 2026-12-18):** show the 5–10 friends who use it the Pro price ($3/month or $24/year) and ask who would pay.
- **Too low:** everyone says yes immediately → try $4/month for the next person.
- **Too high:** people like the AI but won't pay → test a one-off price for the local app instead of a subscription.
- **Existing users** keep their price for a year when it changes.
