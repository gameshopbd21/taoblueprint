# HackQuest Submission — TaoBlueprint

**Project name:** TaoBlueprint — Bittensor Subnet Mechanism Studio
**Track:** Developer Tools & Infrastructure ($3,000)
**Team:** PixelForge Studio (solo)

## Short description

TaoBlueprint lets a subnet builder design and stress-test an incentive
mechanism in plain English before spending anything on chain. Tune validator
scoring weights, run simulated tempos against copycat and lazy miners plus a
rogue validator, watch emissions and a dTAO-style alpha price respond, then
export a builder-ready blueprint and pitch.

## Problem

Subnet builders choose scoring weights by gut feel and discover gaming —
copycats, lazy cheap work, outlier validators, emission concentration — only
after launch, when fixing the mechanism is expensive and public.

## Solution

An off-chain mechanism studio: commodity and buyer in plain English,
five-trait validator scoring (quality, grounding/proof, speed, uptime, cost),
median-clipped consensus, 41/41/18 emission split, constant-product alpha
AMM, plain-language health flags, and one-click blueprint/pitch export. The
same scoring engine ships as a dependency-free Python CLI with unit tests.

## Why Bittensor

Every subnet is an incentive mechanism first and a model second. TaoBlueprint
serves the exact moment Bittensor builders face before testnet: proving the
mechanism rewards real work and starves gaming. Better mechanisms mean
healthier subnets, which is the network's core value proposition under dTAO.

## Go-to-market

Free open-source studio to win builder mindshare; paid tier for metagraph
calibration, commit–reveal plug-ins, and generated testnet deployment
checklists. First users: hackathon teams and new subnet owners who must show
a credible mechanism to validators and stakers.

## Deliverables checklist

- [x] Working prototype (`index.html`, runs locally, no dependencies)
- [x] Scoring engine CLI (`mechanism.py`) with unit tests (`tests/`)
- [x] README with setup instructions and honest scope
- [ ] Public GitHub repository (push this folder)
- [ ] Demo video / live walkthrough (record the web UI, 2–3 minutes)
- [ ] Short pitch (export from the app, or use this file)

## Notes

- Testnet NetUID is required only for Track 1 (Build a Subnet); this entry is
  Track 2, so no wallet or testnet deployment is needed to submit.
- Prize payout is on-chain USDC subject to KYC/sanctions verification if the
  project wins.
- Built new for this hackathon; no pre-existing project code.
