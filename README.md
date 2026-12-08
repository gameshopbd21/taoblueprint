# TaoBlueprint — Bittensor Subnet Mechanism Studio

**Track:** Developer Tools & Infrastructure — 2026 Bittensor Global Hackathon (HackQuest)

Most subnet ideas die before testnet, not because the idea is weak, but because
the incentive mechanism is never stress-tested. A builder picks scoring
weights by gut feel, launches, and only then discovers that copycat miners,
lazy cheap work, or one outlier validator can capture the emissions.

TaoBlueprint fixes that step. It is an off-chain design studio where a subnet
builder describes the digital commodity in plain English, tunes validator
scoring weights, and immediately sees — across simulated tempos — who earns,
whether gaming strategies profit, how concentrated emissions become, and how
a dTAO-style alpha price responds to mechanism health. One click exports a
builder-ready blueprint (JSON) and a pitch summary (Markdown).

## What it does

- **Plain-English subnet design** — commodity, buyer, and miner task become a
  structured mechanism spec.
- **Validator scoring tuner** — quality, grounding/proof, speed, uptime, and
  cost weights, normalized automatically.
- **Adversarial miner field** — the simulation includes a copycat miner that
  mirrors the leader's visible output and a lazy miner that returns cheap,
  thin work. Healthy weights make both unprofitable.
- **Outlier-validator clipping** — validator views are median-clipped, so one
  rogue validator boosting a favorite cannot redirect a tempo.
- **Emission model** — miners 41% / validators 41% / subnet owner 18%.
- **dTAO-style alpha AMM** — constant-product TAO/alpha pool; staking demand
  follows mechanism health, so price discovery is visible before launch.
- **Health check** — plain-language red flags: low grounding weight,
  speed/cost dominance, emission concentration.
- **Export** — blueprint JSON and pitch Markdown for the submission form,
  investor update, or validator implementation spec.

## Run it

Web UI (no build step, no dependencies):

```bash
open index.html        # or double-click the file
```

Scoring engine CLI (Python 3, standard library only):

```bash
python3 mechanism.py --tempos 24 --emission 10
```

Tests:

```bash
python3 -m unittest discover -s tests -v
```

## How the scoring works

Each miner is scored on five traits in `[0, 1]`. The validator score is the
weighted sum, with weights normalized to 1. Consensus applies median clipping
(±0.15) across validator views before averaging. Miner emissions for a tempo
are split in proportion to consensus scores. The alpha pool keeps
`TAO_reserve × alpha_reserve` constant; staking TAO in raises the alpha price.

## Honest scope

TaoBlueprint is a **design and simulation tool**. It does not connect a
wallet, submit weights on chain, deploy a subnet, or reproduce Yuma Consensus
exactly. It models the trade-offs a builder must decide *before* testnet, so
the expensive mistakes happen in simulation instead of on chain.

## Roadmap

1. Port the scoring engine into a reference validator implementation.
2. Import real metagraph snapshots to calibrate the miner field.
3. Commit–reveal and proof-check plug-ins per commodity type.
4. One-click testnet deployment checklist generated from the blueprint.

## Disclosure

Built new for this hackathon (December 2026). No pre-existing project code.
