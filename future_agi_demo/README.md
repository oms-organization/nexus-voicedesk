# Nexus ShopMate — Reliable AI Retail Agent

Future AGI Hacks, Real business problems, OMS IT Nexus team. A distinct reliability pilot added after 15 December 2026. It reuses the existing public fictional ShopMate ledger, adds a locally trained multilingual Naive Bayes intent classifier with explicit sensitive-action boundaries, and evaluates actual runs with Future AGI's official Agent Learning Kit (local contains evaluator plus transactional invariants). No paid model, real store data, or actual payments.

## Reproduce from repository root (Python 3.12)
```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt -r future_agi_demo/requirements-eval.txt
python -m future_agi_demo.run_eval
python -m future_agi_demo.retail_agent
uvicorn app:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000/reliability. The app uses the actual local trained classifier and a fresh fictional ledger on every read-only question. For an order-approval demonstration open the original /shop route. The evaluation report is recorded, not a live Future AGI dashboard; rerun the CLI to update it. The wrong-price negative control must be detected. The exact sample scenarios and training examples are synthetic, documented in source, not a claim of production accuracy. No LLM or telephony integration is claimed for this pilot.

Official SDK: https://docs.futureagi.com/docs/agent-learning-kit/evals . Copyright/license: see repository MIT LICENSE; Future AGI SDK is a separate dependency under its own terms.
