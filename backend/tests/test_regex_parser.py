import pytest

from app.parsing.regex import extract_budget
from app.parsing.schema import BudgetType


@pytest.mark.parametrize(
    ("text", "amount"),
    [
        ("Fixed-price - Est. Budget: $500", 500),
        ("Fixed price\nEst. budget: $1,200.50", 1200.5),
        ("Budget: $75", 75),
        ("$300\nFixed-price\nIntermediate", 300),
        ("Estimated budget $2,000", 2000),
    ],
)
def test_extract_fixed_budget(text, amount):
    budget = extract_budget(text)
    assert budget.type == BudgetType.FIXED
    assert budget.min == budget.max == amount


def test_extract_budget_returns_none_without_money():
    assert extract_budget("Looking for a long term partner, budget negotiable") is None


@pytest.mark.parametrize(
    ("text", "low", "high"),
    [
        ("Hourly: $25.00-$40.00", 25, 40),
        ("Hourly - $15 to $30", 15, 30),
        ("$30.00 - $55.00\nHourly", 30, 55),
        ("Pay is $20/hr for the right person", 20, 20),
        ("Hourly rate: $45", 45, 45),
        ("$18 – $22 per hour", 18, 22),
    ],
)
def test_extract_hourly_budget(text, low, high):
    budget = extract_budget(text)
    assert budget.type == BudgetType.HOURLY
    assert (budget.min, budget.max) == (low, high)


def test_hourly_wins_over_a_budget_line():
    # Upwork shows "Hourly" jobs with a separate project budget line sometimes.
    budget = extract_budget("Hourly: $30-$50\nProject budget: $2,000")
    assert budget.type == BudgetType.HOURLY


@pytest.mark.parametrize(
    ("text", "amount", "currency"),
    [
        ("Budget: $1.5k", 1500, "USD"),
        ("Budget: US$ 800", 800, "USD"),
        ("Budget: £250", 250, "GBP"),
        ("Est. budget: €3,000", 3000, "EUR"),
        ("Budget: PKR 50,000", 50000, "PKR"),
        ("Budget: Rs. 25000", 25000, "PKR"),
    ],
)
def test_extract_budget_currencies(text, amount, currency):
    budget = extract_budget(text)
    assert budget.min == amount
    assert budget.currency == currency


def test_hourly_range_keeps_currency():
    budget = extract_budget("Hourly: £20 - £35")
    assert (budget.min, budget.max, budget.currency) == (20, 35, "GBP")


def test_parse_money_rejects_plain_numbers():
    from app.parsing.regex import parse_money

    with pytest.raises(ValueError):
        parse_money("500")


@pytest.mark.parametrize(
    ("text", "level"),
    [
        ("$500\nFixed-price\nIntermediate\nExperience level", "intermediate"),
        ("Hourly\nExpert\nI am willing to pay higher rates", "expert"),
        ("Entry level\nI am looking for freelancers with the lowest rates", "entry"),
        ("Seniority level\nMid-Senior level", "expert"),
        ("We need a junior React dev", "entry"),
        ("Mid-level Laravel developer", "intermediate"),
        ("Build my site", None),
    ],
)
def test_extract_level(text, level):
    from app.parsing.regex import extract_level

    assert extract_level(text) == level


def test_upwork_tier_line_beats_words_in_the_description():
    from app.parsing.regex import extract_level

    text = "Help our senior team ship faster.\n\nEntry level\nProject type: one-time"
    assert extract_level(text) == "entry"


@pytest.mark.parametrize(
    ("text", "duration"),
    [
        ("Hourly\nMore than 6 months\n30+ hrs/week", "more than 6 months"),
        ("1 to 3 months, Less than 30 hrs/week", "1 to 3 months"),
        ("Less than a month", "less than 1 month"),
        ("Duration: 2 weeks", "2 weeks"),
        ("Timeline is 10 days", "10 days"),
        ("Deadline: 3-4  weeks", "3-4 weeks"),
        ("No rush", None),
    ],
)
def test_extract_duration(text, duration):
    from app.parsing.regex import extract_duration

    assert extract_duration(text) == duration


@pytest.mark.parametrize(
    ("text", "verified"),
    [
        ("Payment method verified", True),
        ("Payment verified\nRating 5.0", True),
        ("Payment method not verified", False),
        ("No client info", None),
    ],
)
def test_extract_payment_verified(text, verified):
    from app.parsing.regex import extract_client

    assert extract_client(text).payment_verified is verified


@pytest.mark.parametrize(
    ("text", "rating", "reviews"),
    [
        ("4.95 of 23 reviews", 4.95, 23),
        ("Rated 4.8 out of 5", 4.8, None),
        ("4.9 of 1,204 reviews", 4.9, 1204),
        ("Rated 4.7 out of 5 stars from 12 reviews", 4.7, 12),
        ("We need 3 of 4 pages done", None, None),
    ],
)
def test_extract_client_rating(text, rating, reviews):
    from app.parsing.regex import extract_client

    stats = extract_client(text)
    assert stats.rating == rating
    assert stats.reviews == reviews


@pytest.mark.parametrize(
    ("text", "spent", "hires"),
    [
        ("$10K+ total spent\n15 hires, 3 active", 10_000, 15),
        ("$1.2M total spent\n230 hires", 1_200_000, 230),
        ("$450 total spent\n1 hire", 450, 1),
        ("$0 total spent", 0, None),
    ],
)
def test_extract_client_spend_and_hires(text, spent, hires):
    from app.parsing.regex import extract_client

    stats = extract_client(text)
    assert stats.total_spent == spent
    assert stats.hires == hires


@pytest.mark.parametrize(
    ("text", "country"),
    [
        ("About the client\nPayment verified\nUnited States\nNew York 3:20 AM", "United States"),
        ("about the client\nPAKISTAN\nLahore", "Pakistan"),
        ("Client location: Germany", "Germany"),
        ("Location: USA", "United States"),
        ("We sell to customers in the United States and Canada", None),
    ],
)
def test_extract_country(text, country):
    from app.parsing.regex import extract_client

    assert extract_client(text).country == country


@pytest.mark.parametrize(
    ("text", "proposals"),
    [
        ("Proposals: Less than 5", "less than 5"),
        ("Proposals:  10 to 15", "10 to 15"),
        ("Proposals: 50+", "50+"),
        ("Over 100 applicants", "100+"),
        ("34 applicants", "34"),
        ("Be the first to apply", None),
    ],
)
def test_extract_proposals(text, proposals):
    from app.parsing.regex import extract_proposals

    assert extract_proposals(text) == proposals


@pytest.mark.parametrize(
    ("text", "connects"),
    [
        ("6 Connects to submit a proposal", 6),
        ("Required Connects to submit a proposal: 16", 16),
        ("Send a proposal for: 12 Connects", 12),
        ("Available Connects: 80", None),
    ],
)
def test_extract_connects(text, connects):
    from app.parsing.regex import extract_connects

    assert extract_connects(text) == connects


UPWORK_PAGE = """Python developer for FastAPI booking backend
Posted 3 hours ago
Worldwide
We need an API for our clinic booking app. Postgres, Docker, deployed on AWS.
Hourly: $25.00-$40.00
1 to 3 months
Intermediate
Proposals: 10 to 15
Send a proposal for: 16 Connects
About the client
Payment method verified
4.9 of 31 reviews
United States
$20K+ total spent
42 hires, 5 active
"""


def test_regex_prepass_reads_a_full_upwork_page():
    from app.parsing.regex import regex_prepass

    parsed = regex_prepass(UPWORK_PAGE)
    assert parsed.budget.type == BudgetType.HOURLY
    assert (parsed.budget.min, parsed.budget.max) == (25, 40)
    assert parsed.duration == "1 to 3 months"
    assert parsed.level == "intermediate"
    assert parsed.proposals == "10 to 15"
    assert parsed.connects == 16
    assert parsed.skills == ["Python", "FastAPI", "PostgreSQL", "AWS", "Docker"]
    c = parsed.client
    assert (c.payment_verified, c.rating, c.reviews) == (True, 4.9, 31)
    assert (c.country, c.total_spent, c.hires) == ("United States", 20_000, 42)
    assert parsed.title is None


@pytest.mark.parametrize(
    ("text", "remote"),
    [
        ("Backend Engineer (Contract, Remote)", True),
        ("Posted 3 hours ago\nWorldwide\nWe need an API", True),
        ("Fully remote team across 4 time zones", True),
        ("On-site in Lahore, 5 days a week", False),
        ("Hybrid: 2 days in our Dubai office", False),
        ("Fix my TV remote control app", None),
        ("Build a landing page", None),
    ],
)
def test_extract_remote(text, remote):
    from app.parsing.regex import extract_remote

    assert extract_remote(text) is remote
