"""Tests for pricing estimation."""

from tokentracker.pricing import estimate_cost


def test_known_model():
    cost = estimate_cost("gpt-4o", input_tokens=1000, output_tokens=500)
    assert cost is not None
    # 1000 * 2.50/1M + 500 * 10.00/1M = 0.0025 + 0.005 = 0.0075
    assert abs(cost - 0.0075) < 0.0001


def test_gpt_5_4_mini():
    """gpt-5.4-mini was missing while gpt-5.4 was priced (issue #3)."""
    cost = estimate_cost("gpt-5.4-mini", input_tokens=1_000_000, output_tokens=0)
    assert cost is not None
    assert abs(cost - 0.75) < 1e-9


def test_gpt_5_4_mini_openrouter_prefix():
    cost = estimate_cost("openai/gpt-5.4-mini", input_tokens=0, output_tokens=1_000_000)
    assert cost is not None
    assert abs(cost - 4.50) < 1e-9


def test_gpt_5_4_mini_dated_suffix():
    """The dashed-date strip must also reach the new entry."""
    cost = estimate_cost("gpt-5.4-mini-2026-11-01", input_tokens=1_000_000, output_tokens=0)
    assert cost is not None
    assert abs(cost - 0.75) < 1e-9


def test_unknown_model():
    cost = estimate_cost("some-random-model", input_tokens=1000, output_tokens=500)
    assert cost is None


def test_openrouter_prefix():
    cost = estimate_cost("openai/gpt-4o", input_tokens=1000, output_tokens=500)
    assert cost is not None
    assert cost > 0


def test_zero_tokens():
    cost = estimate_cost("gpt-4o", input_tokens=0, output_tokens=0)
    assert cost == 0.0


def test_date_suffix():
    """OpenAI returns model names like gpt-4o-2024-08-06."""
    cost = estimate_cost("gpt-4o-2024-08-06", input_tokens=1000, output_tokens=500)
    assert cost is not None
    assert abs(cost - 0.0075) < 0.0001


def test_date_suffix_mini():
    cost = estimate_cost("gpt-4o-mini-2024-07-18", input_tokens=1000, output_tokens=500)
    assert cost is not None
    assert cost > 0


def test_prefix_plus_date_suffix():
    cost = estimate_cost("openai/gpt-4o-2024-08-06", input_tokens=1000, output_tokens=500)
    assert cost is not None


def test_openrouter_wrapper_prefix():
    cost = estimate_cost(
        "openrouter/openai/gpt-4o-2024-08-06",
        input_tokens=1000,
        output_tokens=500,
    )
    assert cost is not None
    assert abs(cost - 0.0075) < 0.0001


def test_variant_suffix():
    cost = estimate_cost("openai/gpt-4o:nitro", input_tokens=1000, output_tokens=500)
    assert cost is not None
    assert abs(cost - 0.0075) < 0.0001


def test_model_matching_is_case_insensitive():
    cost = estimate_cost("OPENAI/GPT-4O", input_tokens=1000, output_tokens=500)
    assert cost is not None
    assert abs(cost - 0.0075) < 0.0001


def test_current_anthropic_opus():
    """Claude Opus 4.8: $5 input / $25 output per 1M."""
    cost = estimate_cost("claude-opus-4-8", input_tokens=1_000_000, output_tokens=1_000_000)
    assert cost is not None
    assert abs(cost - (5.00 + 25.00)) < 0.0001


def test_current_anthropic_sonnet():
    """Claude Sonnet 5: $2 input / $10 output per 1M (legacy tier since 5.5)."""
    cost = estimate_cost("claude-sonnet-5", input_tokens=1000, output_tokens=500)
    assert cost is not None
    # 1000 * 2.00/1M + 500 * 10.00/1M = 0.002 + 0.005
    assert abs(cost - 0.007) < 0.0001


def test_claude_55_family():
    """Claude 5.5 generation: Opus $4/$20, Sonnet $2/$10, Haiku $0.10/$0.50."""
    cost = estimate_cost("claude-opus-5-5", input_tokens=1_000_000, output_tokens=1_000_000)
    assert cost is not None
    assert abs(cost - (4.00 + 20.00)) < 0.0001
    cost = estimate_cost("claude-sonnet-5-5", input_tokens=1_000_000, output_tokens=0)
    assert cost is not None
    assert abs(cost - 2.00) < 0.0001
    cost = estimate_cost("claude-haiku-5-5", input_tokens=1_000_000, output_tokens=1_000_000)
    assert cost is not None
    assert abs(cost - (0.10 + 0.50)) < 0.0001


def test_claude_fable_and_opus_5():
    """Fable 5.1: $10/$50; Opus 5: $5/$25 per 1M."""
    cost = estimate_cost("claude-fable-5-1", input_tokens=100_000, output_tokens=10_000)
    assert cost is not None
    # 100_000 * 10/1M + 10_000 * 50/1M = 1.0 + 0.5
    assert abs(cost - 1.5) < 0.0001
    cost = estimate_cost("anthropic/claude-opus-5", input_tokens=1_000_000, output_tokens=0)
    assert cost is not None
    assert abs(cost - 5.00) < 0.0001


def test_current_openai_flagship():
    """GPT-5.5: $5 input / $30 output per 1M."""
    cost = estimate_cost("gpt-5.5", input_tokens=1_000_000, output_tokens=1_000_000)
    assert cost is not None
    assert abs(cost - (5.00 + 30.00)) < 0.0001


def test_current_model_openrouter_prefix():
    cost = estimate_cost("anthropic/claude-opus-4-8", input_tokens=1000, output_tokens=500)
    assert cost is not None
    assert cost > 0


def test_anthropic_compact_date_suffix():
    """Anthropic API ids carry a compact date suffix, e.g. claude-haiku-4-5-20251001;
    it must normalize to the base model rather than falling through as unknown."""
    cost = estimate_cost("claude-haiku-4-5-20251001", input_tokens=1000, output_tokens=500)
    assert cost is not None
    assert cost > 0
