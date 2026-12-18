"""Sample jobs and portfolio notes for the demo. All of it is invented."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SeedJob:
    title: str
    url: str
    raw_text: str


@dataclass(frozen=True)
class SeedNote:
    title: str
    source: str
    content: str


JOBS = [
    SeedJob(
        title="FastAPI backend for a booking app",
        url="https://www.upwork.com/jobs/~demo-fastapi-booking",
        raw_text=(
            "FastAPI backend for a booking app\n"
            "We need a Python developer to build a REST API with FastAPI and PostgreSQL "
            "for a small booking app. Auth, bookings, email reminders and tests.\n"
            "Fixed price: $1,200. Intermediate level. 1 to 3 months.\n"
            "Payment method verified. Client rating 4.9 of 5, 18 reviews, $14K total spent.\n"
            "Proposals: 10 to 15."
        ),
    ),
    SeedJob(
        title="Scrape product listings into a spreadsheet",
        url="https://www.upwork.com/jobs/~demo-scraper",
        raw_text=(
            "Scrape product listings into a spreadsheet\n"
            "Looking for a Python scraper that collects product names and prices from "
            "three public shop sites into a Google Sheet every night. Playwright or "
            "requests are both fine.\n"
            "Hourly: $20 to $35. Entry level. Less than 1 month.\n"
            "Payment method verified. Client rating 4.6 of 5, 5 reviews.\n"
            "Proposals: 5 to 10."
        ),
    ),
    SeedJob(
        title="Next.js dashboard for a logistics startup",
        url="https://www.upwork.com/jobs/~demo-nextjs-dashboard",
        raw_text=(
            "Next.js dashboard for a logistics startup\n"
            "We have a REST API and need a clean Next.js and Tailwind dashboard with "
            "tables, filters and charts. TypeScript required.\n"
            "Fixed price: $2,500. Expert level. 3 to 6 months.\n"
            "Payment method verified. Client rating 5.0 of 5, 42 reviews, $80K total spent.\n"
            "Proposals: 20 to 50."
        ),
    ),
    SeedJob(
        title="Urgent data entry, pay by gift card",
        url="https://www.upwork.com/jobs/~demo-scam",
        raw_text=(
            "Urgent data entry, no experience needed\n"
            "Easy typing work, $50 per hour. Message me on Telegram @fastpay_jobs to "
            "start today. You must pay a $30 registration fee first, refunded after "
            "your first task. Payment in crypto or gift cards.\n"
            "Payment method not verified. No reviews yet."
        ),
    ),
]

NOTES = [
    SeedNote(
        title="Clinic booking API",
        source="demo:clinic-api",
        content=(
            "# Clinic booking API\n\n"
            "Built a FastAPI and PostgreSQL service for a small clinic: patient auth, "
            "appointment slots, email reminders with a background worker, 95% test "
            "coverage with pytest. Deployed with Docker on a single VPS."
        ),
    ),
    SeedNote(
        title="Price tracker scraper",
        source="demo:price-tracker",
        content=(
            "# Price tracker scraper\n\n"
            "Python and Playwright scraper that tracks prices on several shop sites and "
            "writes nightly results to Google Sheets. Handles retries, rate limits and "
            "layout changes with selector fallbacks."
        ),
    ),
    SeedNote(
        title="Ops dashboard",
        source="demo:ops-dashboard",
        content=(
            "# Ops dashboard\n\n"
            "Next.js, TypeScript and Tailwind dashboard over a REST API: sortable "
            "tables, filters, charts and role-based pages for an operations team."
        ),
    ),
]
