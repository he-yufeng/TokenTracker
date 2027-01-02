"""Model pricing data (cost per 1M tokens)."""

from __future__ import annotations

# Prices in USD per 1M tokens: (input_cost, output_cost)
# Updated October 2026 against the official vendor pages (claude.com/pricing,
# openai.com/api/pricing): added the Claude 5.5 generation + Fable 5/5.1 and
# Opus 5, and corrected claude-sonnet-5 to its current legacy-tier price
# ($2/$10; it launched at $3/$15 and was cut when 5.5 shipped).
# Added gpt-5.4-mini (0.75/4.50) on 2026-12-26 from the model's own OpenAI page:
# https://developers.openai.com/api/docs/models/gpt-5.4-mini
# Add new models as needed.
MODEL_PRICES: dict[str, tuple[float, float]] = {
    # OpenAI
    "gpt-5.5": (5.00, 30.00),
    "gpt-5.4": (2.50, 15.00),
    "gpt-5": (1.25, 10.00),
    "gpt-5.4-mini": (0.75, 4.50),
    "gpt-5-mini": (0.25, 2.00),
    "gpt-4o": (2.50, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4-turbo": (10.00, 30.00),
    "gpt-4": (30.00, 60.00),
    "gpt-3.5-turbo": (0.50, 1.50),
    "o1": (15.00, 60.00),
    "o1-mini": (1.10, 4.40),
    "o3-mini": (1.10, 4.40),
    # Anthropic
    "claude-fable-5-1": (10.00, 50.00),
    "claude-fable-5": (10.00, 50.00),
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    # Haiku 5.5 doubles to $0.50/$2.50 for prompts over 100K tokens; the base
    # rate is what most workloads hit.
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-opus-5": (5.00, 25.00),
    "claude-sonnet-5": (2.00, 10.00),
    "claude-opus-4-8": (5.00, 25.00),
    "claude-opus-4-6": (15.00, 75.00),
    "claude-sonnet-4-6": (3.00, 15.00),
    "claude-haiku-4-5": (0.80, 4.00),
    "claude-3-5-sonnet-20241022": (3.00, 15.00),
    "claude-3-haiku-20240307": (0.25, 1.25),
    # Anthropic via OpenRouter
    "anthropic/claude-fable-5-1": (10.00, 50.00),
    "anthropic/claude-opus-5-5": (4.00, 20.00),
    "anthropic/claude-sonnet-5-5": (2.00, 10.00),
    "anthropic/claude-haiku-5-5": (0.10, 0.50),
    "anthropic/claude-opus-5": (5.00, 25.00),
    "anthropic/claude-opus-4-8": (5.00, 25.00),
    "anthropic/claude-sonnet-5": (2.00, 10.00),
    "anthropic/claude-sonnet-4": (3.00, 15.00),
    "anthropic/claude-opus-4-6": (15.00, 75.00),
    "anthropic/claude-haiku-4-5": (0.80, 4.00),
    # OpenAI via OpenRouter
    "openai/gpt-5.5": (5.00, 30.00),
    "openai/gpt-5.4": (2.50, 15.00),
    "openai/gpt-5.4-mini": (0.75, 4.50),
    "openai/gpt-4o": (2.50, 10.00),
    "openai/gpt-4o-mini": (0.15, 0.60),
    # Google
    "google/gemini-2.5-pro": (1.25, 10.00),
    "google/gemini-2.5-flash": (0.15, 0.60),
    # DeepSeek
    "deepseek/deepseek-chat": (0.14, 0.28),
    "deepseek/deepseek-reasoner": (0.55, 2.19),
    # Meta (via OpenRouter)
    "meta-llama/llama-3.1-405b-instruct": (2.00, 2.00),
    "meta-llama/llama-3.1-70b-instruct": (0.52, 0.75),
    "meta-llama/llama-3.1-8b-instruct": (0.05, 0.08),
}


def _normalize_model_name(model: str) -> str | None:
    """Try to match a model name to our pricing table, handling date suffixes and prefixes.

    OpenAI returns names like 'gpt-4o-2024-08-06', OpenRouter uses 'openai/gpt-4o', etc.
    """
    import re

    cleaned = model.strip().lower()
    candidates = [cleaned]

    # OpenRouter sometimes adds a variant marker, e.g. openai/gpt-4o:nitro.
    if ":" in cleaned:
        candidates.append(cleaned.split(":", 1)[0])

    # Some proxy logs include an extra routing prefix before the provider.
    if cleaned.startswith("openrouter/"):
        candidates.append(cleaned[len("openrouter/") :])

    provider_prefixes = ("openai/", "anthropic/", "google/", "deepseek/", "meta-llama/")
    for candidate in list(candidates):
        for prefix in provider_prefixes:
            if candidate.startswith(prefix):
                candidates.append(candidate[len(prefix) :])

    # OpenAI uses a dashed date suffix (gpt-4o-2024-08-06); Anthropic uses a
    # compact one (claude-haiku-4-5-20251001). Strip both to the base model id.
    for candidate in list(candidates):
        candidates.append(re.sub(r"-\d{4}-\d{2}-\d{2}$", "", candidate))
        candidates.append(re.sub(r"-\d{8}$", "", candidate))

    seen: set[str] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        if candidate in MODEL_PRICES:
            return candidate

    return None


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """Estimate cost in USD for a given model and token counts.

    Returns None if the model isn't in the pricing table.
    """
    key = _normalize_model_name(model)
    if key is None:
        return None
    input_cost, output_cost = MODEL_PRICES[key]
    return (input_tokens * input_cost + output_tokens * output_cost) / 1_000_000


def blended_price(model: str) -> float | None:
    """Average of input and output price per 1M tokens, or None if the model is unknown.

    Useful for ranking models by rough relative cost without knowing the token mix.
    """
    key = _normalize_model_name(model)
    if key is None:
        return None
    input_cost, output_cost = MODEL_PRICES[key]
    return (input_cost + output_cost) / 2
