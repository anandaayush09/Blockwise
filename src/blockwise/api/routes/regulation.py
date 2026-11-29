"""Regulation endpoints.

POST /regulation/ask      body: {question} -> RegulationAnswer (answer + clause citations)
POST /regulation/imbalance  body: {date, scheduled_mw[96], actual_mw[96]} -> ImbalanceQuote (deterministic, no LLM)

The imbalance endpoint must work with no LLM configured: it is the same code the backtest uses.
"""

from __future__ import annotations
