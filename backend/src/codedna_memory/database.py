from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from .constants import (
    LEDGER_BANK_ID,
    LEDGER_CANDIDATE_PR_DIFF,
    LEDGER_CANDIDATE_PR_ID,
    LEDGER_DECISION_ID,
    LEDGER_DOCUMENT_ID,
    LEDGER_PR_DIFF,
    LEDGER_PR_ID,
    LEDGER_REPOSITORY_ID,
    LEDGER_REPOSITORY_SLUG,
    PAYMENTS_BANK_ID,
    PAYMENTS_CANDIDATE_PR_DIFF,
    PAYMENTS_CANDIDATE_PR_ID,
    PAYMENTS_DECISION_ID,
    PAYMENTS_DOCUMENT_ID,
    PAYMENTS_PR_DIFF,
    PAYMENTS_PR_ID,
    PAYMENTS_REPOSITORY_ID,
    PAYMENTS_REPOSITORY_SLUG,
    ACCESS_BANK_ID,
    ACCESS_CANDIDATE_PR_DIFF,
    ACCESS_CANDIDATE_PR_ID,
    ACCESS_DECISION_ID,
    ACCESS_DOCUMENT_ID,
    ACCESS_PR_DIFF,
    ACCESS_PR_ID,
    ACCESS_REPOSITORY_ID,
    ACCESS_REPOSITORY_SLUG,
    ACME_BANK_ID,
    ACME_REPOSITORY_ID,
    ACME_REPOSITORY_SLUG,
    ANALYTICS_BANK_ID,
    ANALYTICS_CANDIDATE_PR_DIFF,
    ANALYTICS_CANDIDATE_PR_ID,
    ANALYTICS_DECISION_ID,
    ANALYTICS_DOCUMENT_ID,
    ANALYTICS_PR_DIFF,
    ANALYTICS_PR_ID,
    ANALYTICS_REPOSITORY_ID,
    ANALYTICS_REPOSITORY_SLUG,
    BILLING_BANK_ID,
    BILLING_CANDIDATE_PR_DIFF,
    BILLING_CANDIDATE_PR_ID,
    BILLING_DECISION_ID,
    BILLING_DOCUMENT_ID,
    BILLING_PR_DIFF,
    BILLING_PR_ID,
    BILLING_REPOSITORY_ID,
    BILLING_REPOSITORY_SLUG,
    WAREHOUSE_BANK_ID,
    WAREHOUSE_CANDIDATE_PR_DIFF,
    WAREHOUSE_CANDIDATE_PR_ID,
    WAREHOUSE_DECISION_ID,
    WAREHOUSE_DOCUMENT_ID,
    WAREHOUSE_PR_DIFF,
    WAREHOUSE_PR_ID,
    WAREHOUSE_REPOSITORY_ID,
    WAREHOUSE_REPOSITORY_SLUG,
    NOTIFICATIONS_BANK_ID,
    NOTIFICATIONS_CANDIDATE_PR_DIFF,
    NOTIFICATIONS_CANDIDATE_PR_ID,
    NOTIFICATIONS_DECISION_ID,
    NOTIFICATIONS_DOCUMENT_ID,
    NOTIFICATIONS_PR_DIFF,
    NOTIFICATIONS_PR_ID,
    NOTIFICATIONS_REPOSITORY_ID,
    NOTIFICATIONS_REPOSITORY_SLUG,
    CANDIDATE_PR_DIFF,
    CANDIDATE_PR_ID,
    DECISION_ID,
    DOCUMENT_ID,
    SOURCE_PR_ID,
    SUPERSESSION_CANDIDATE_PR_ID,
    SUPERSESSION_SOURCE_PR_ID,
)
from .models import Base, Decision, MemoryDocument, PullRequest, Repository


def create_database_engine(database_url: str) -> Engine:
    url = make_url(database_url)
    if url.get_backend_name() == "sqlite" and url.database not in (None, ":memory:"):
        Path(url.database).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)

    engine = create_engine(database_url)
    if url.get_backend_name() == "sqlite":

        @event.listens_for(engine, "connect")
        def enable_sqlite_foreign_keys(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


def initialize_schema(engine: Engine) -> None:
    Base.metadata.create_all(engine)
    if engine.dialect.name != "sqlite":
        return
    with engine.begin() as connection:
        _add_column_if_missing(
            connection, "decisions", "supersedes_decision_id", "VARCHAR(80)"
        )
        _add_column_if_missing(
            connection,
            "review_jobs",
            "kind",
            "VARCHAR(24) NOT NULL DEFAULT 'review'",
        )
        _add_column_if_missing(
            connection, "review_jobs", "baseline_run_id", "VARCHAR(80)"
        )
        _backfill_supersedes_decision_id(connection)


def _column_names(connection, table: str) -> set[str]:
    rows = connection.execute(text(f"PRAGMA table_info({table})")).fetchall()
    return {row[1] for row in rows}


def _add_column_if_missing(connection, table: str, column: str, ddl: str) -> None:
    names = _column_names(connection, table)
    if not names or column in names:
        return
    connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}"))


def _backfill_supersedes_decision_id(connection) -> None:
    if "supersedes_decision_id" not in _column_names(connection, "decisions"):
        return
    rows = connection.execute(
        text("SELECT id, scope_json, supersedes_decision_id FROM decisions")
    ).fetchall()
    for row in rows:
        if row[2]:
            continue
        try:
            scope = json.loads(row[1] or "")
        except json.JSONDecodeError:
            continue
        if not isinstance(scope, dict):
            continue
        previous = scope.get("supersedes")
        if isinstance(previous, str) and previous:
            connection.execute(
                text(
                    "UPDATE decisions SET supersedes_decision_id = :previous "
                    "WHERE id = :decision_id"
                ),
                {"previous": previous, "decision_id": row[0]},
            )


def session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_synthetic_provenance(session: Session) -> None:
    acme = session.get(Repository, ACME_REPOSITORY_ID)
    if acme is None:
        session.add(
            Repository(
                id=ACME_REPOSITORY_ID,
                slug=ACME_REPOSITORY_SLUG,
                display_name="Acme Commerce (synthetic)",
                hindsight_bank_id=ACME_BANK_ID,
            )
        )
    analytics = session.get(Repository, ANALYTICS_REPOSITORY_ID)
    if analytics is None:
        session.add(
            Repository(
                id=ANALYTICS_REPOSITORY_ID,
                slug=ANALYTICS_REPOSITORY_SLUG,
                display_name="Analytics Service (synthetic)",
                hindsight_bank_id=ANALYTICS_BANK_ID,
            )
        )
    if session.get(Repository, BILLING_REPOSITORY_ID) is None:
        session.add(Repository(
            id=BILLING_REPOSITORY_ID, slug=BILLING_REPOSITORY_SLUG,
            display_name="Billing Service (synthetic)", hindsight_bank_id=BILLING_BANK_ID,
        ))
    if session.get(Repository, WAREHOUSE_REPOSITORY_ID) is None:
        session.add(Repository(
            id=WAREHOUSE_REPOSITORY_ID, slug=WAREHOUSE_REPOSITORY_SLUG,
            display_name="Warehouse Service (synthetic)", hindsight_bank_id=WAREHOUSE_BANK_ID,
        ))
    if session.get(Repository, NOTIFICATIONS_REPOSITORY_ID) is None:
        session.add(Repository(
            id=NOTIFICATIONS_REPOSITORY_ID, slug=NOTIFICATIONS_REPOSITORY_SLUG,
            display_name="Notifications Service (synthetic)", hindsight_bank_id=NOTIFICATIONS_BANK_ID,
        ))
    if session.get(Repository, ACCESS_REPOSITORY_ID) is None:
        session.add(Repository(
            id=ACCESS_REPOSITORY_ID, slug=ACCESS_REPOSITORY_SLUG,
            display_name="Access Service (synthetic)", hindsight_bank_id=ACCESS_BANK_ID,
        ))
    if session.get(Repository, PAYMENTS_REPOSITORY_ID) is None:
        session.add(Repository(
            id=PAYMENTS_REPOSITORY_ID, slug=PAYMENTS_REPOSITORY_SLUG,
            display_name="Payments Service (synthetic)", hindsight_bank_id=PAYMENTS_BANK_ID,
        ))
    if session.get(Repository, LEDGER_REPOSITORY_ID) is None:
        session.add(Repository(
            id=LEDGER_REPOSITORY_ID, slug=LEDGER_REPOSITORY_SLUG,
            display_name="Ledger Service (synthetic)", hindsight_bank_id=LEDGER_BANK_ID,
        ))
    session.flush()

    if session.get(PullRequest, SOURCE_PR_ID) is None:
        session.add(
            PullRequest(
                id=SOURCE_PR_ID,
                repository_id=ACME_REPOSITORY_ID,
                number=42,
                title="Preserve audit events for order status transitions",
                description=(
                    "Synthetic historical review confirming the repository-specific "
                    "order transition workflow."
                ),
                diff_text=(
                    "--- a/src/orders/update.ts\n+++ b/src/orders/update.ts\n"
                    "@@ -10,1 +10,1 @@\n-prisma.order.update(...)\n"
                    "+OrderService.transitionOrder(...)\n"
                ),
                created_at=datetime(2026, 10, 1, tzinfo=timezone.utc),
            )
        )
    candidate = session.get(PullRequest, CANDIDATE_PR_ID)
    if candidate is None:
        session.add(
            PullRequest(
                id=CANDIDATE_PR_ID,
                repository_id=ACME_REPOSITORY_ID,
                number=87,
                title="Mark fulfilled orders as shipped",
                description="Synthetic held-out candidate PR; it contains no historical answer.",
                diff_text=CANDIDATE_PR_DIFF,
                created_at=datetime(2026, 10, 20, tzinfo=timezone.utc),
            )
        )
    else:
        candidate.diff_text = CANDIDATE_PR_DIFF
    if session.get(PullRequest, SUPERSESSION_SOURCE_PR_ID) is None:
        session.add(
            PullRequest(
                id=SUPERSESSION_SOURCE_PR_ID,
                repository_id=ACME_REPOSITORY_ID,
                number=103,
                title="Specialize shipped-order transitions",
                description="Synthetic maintainer source for an explicit policy supersession.",
                diff_text=(
                    "--- a/src/orders/shipping.ts\n+++ b/src/orders/shipping.ts\n"
                    "@@ -8,1 +8,1 @@\n-OrderService.transitionOrder(orderId, 'shipped')\n"
                    "+OrderWorkflow.shipOrder(orderId)\n"
                ),
                created_at=datetime(2026, 10, 22, tzinfo=timezone.utc),
            )
        )
    if session.get(PullRequest, SUPERSESSION_CANDIDATE_PR_ID) is None:
        session.add(
            PullRequest(
                id=SUPERSESSION_CANDIDATE_PR_ID,
                repository_id=ACME_REPOSITORY_ID,
                number=120,
                title="Ship replacement orders",
                description="Synthetic held-out candidate for the supersession proof.",
                diff_text=(
                    "--- a/src/orders/replacements.ts\n+++ b/src/orders/replacements.ts\n"
                    "@@ -30,0 +31,1 @@\n+await OrderService.transitionOrder(orderId, 'shipped');\n"
                ),
                created_at=datetime(2026, 10, 25, tzinfo=timezone.utc),
            )
        )
    session.flush()

    if session.get(Decision, DECISION_ID) is None:
        session.add(
            Decision(
                id=DECISION_ID,
                repository_id=ACME_REPOSITORY_ID,
                source_pr_id=SOURCE_PR_ID,
                title="Order status changes must emit audit events",
                rule_text="Use OrderService.transitionOrder() for order status changes.",
                rationale="Direct Prisma status updates bypass required audit-event emission.",
                scope_json=json.dumps(
                    {
                        "paths": ["src/orders/**"],
                        "operations": ["order status mutation"],
                    },
                    sort_keys=True,
                ),
                authority="reviewer_confirmed",
                status="active",
                effective_at=datetime(2026, 10, 1, tzinfo=timezone.utc),
            )
        )
    session.flush()

    if session.get(MemoryDocument, DOCUMENT_ID) is None:
        session.add(
            MemoryDocument(
                document_id=DOCUMENT_ID,
                repository_id=ACME_REPOSITORY_ID,
                decision_id=DECISION_ID,
                bank_id=ACME_BANK_ID,
                ingestion_status="pending",
            )
        )
    if session.get(PullRequest, ANALYTICS_PR_ID) is None:
        session.add(
            PullRequest(
                id=ANALYTICS_PR_ID,
                repository_id=ANALYTICS_REPOSITORY_ID,
                number=11,
                title="Store analytics timestamps in UTC",
                description="Synthetic analytics-service history for timestamp handling.",
                diff_text=ANALYTICS_PR_DIFF,
                created_at=datetime(2026, 10, 18, tzinfo=timezone.utc),
            )
        )
    analytics_candidate = session.get(PullRequest, ANALYTICS_CANDIDATE_PR_ID)
    if analytics_candidate is None:
        session.add(
            PullRequest(
                id=ANALYTICS_CANDIDATE_PR_ID,
                repository_id=ANALYTICS_REPOSITORY_ID,
                number=29,
                title="Record session start metadata",
                description=(
                    "Synthetic held-out analytics candidate; it contains no "
                    "historical answer or source reference."
                ),
                diff_text=ANALYTICS_CANDIDATE_PR_DIFF,
                created_at=datetime(2026, 10, 26, tzinfo=timezone.utc),
            )
        )
    else:
        analytics_candidate.diff_text = ANALYTICS_CANDIDATE_PR_DIFF
    session.flush()
    if session.get(Decision, ANALYTICS_DECISION_ID) is None:
        session.add(
            Decision(
                id=ANALYTICS_DECISION_ID,
                repository_id=ANALYTICS_REPOSITORY_ID,
                source_pr_id=ANALYTICS_PR_ID,
                title="Analytics timestamps are stored in UTC",
                rule_text="Store and compare analytics event timestamps in UTC.",
                rationale=(
                    "Local clock strings drift across regions and make event "
                    "windows impossible to audit."
                ),
                scope_json=json.dumps(
                    {
                        "paths": ["src/events/**"],
                        "operations": ["timestamp persistence"],
                    },
                    sort_keys=True,
                ),
                authority="reviewer_confirmed",
                status="active",
                effective_at=datetime(2026, 10, 18, tzinfo=timezone.utc),
            )
        )
    session.flush()
    if session.get(MemoryDocument, ANALYTICS_DOCUMENT_ID) is None:
        session.add(
            MemoryDocument(
                document_id=ANALYTICS_DOCUMENT_ID,
                repository_id=ANALYTICS_REPOSITORY_ID,
                decision_id=ANALYTICS_DECISION_ID,
                bank_id=ANALYTICS_BANK_ID,
                ingestion_status="pending",
            )
        )
    if session.get(PullRequest, BILLING_PR_ID) is None:
        session.add(PullRequest(
            id=BILLING_PR_ID, repository_id=BILLING_REPOSITORY_ID, number=14,
            title="Scope invoice reads to the organization",
            description="Synthetic historical billing-service review.",
            diff_text=BILLING_PR_DIFF, created_at=datetime(2026, 10, 19, tzinfo=timezone.utc),
        ))
    if session.get(PullRequest, BILLING_CANDIDATE_PR_ID) is None:
        session.add(PullRequest(
            id=BILLING_CANDIDATE_PR_ID, repository_id=BILLING_REPOSITORY_ID, number=38,
            title="Add invoice preview endpoint",
            description="Synthetic held-out invoice preview candidate.",
            diff_text=BILLING_CANDIDATE_PR_DIFF,
            created_at=datetime(2026, 10, 27, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(Decision, BILLING_DECISION_ID) is None:
        session.add(Decision(
            id=BILLING_DECISION_ID, repository_id=BILLING_REPOSITORY_ID,
            source_pr_id=BILLING_PR_ID, title="Invoice reads require organization scope",
            rule_text="Scope invoice lookups to the requesting organization.",
            rationale="An invoice ID alone can expose another organization's billing data.",
            scope_json=json.dumps({"paths": ["src/invoices/**"], "operations": ["invoice reads"]}, sort_keys=True),
            authority="reviewer_confirmed", status="active",
            effective_at=datetime(2026, 10, 19, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(MemoryDocument, BILLING_DOCUMENT_ID) is None:
        session.add(MemoryDocument(
            document_id=BILLING_DOCUMENT_ID, repository_id=BILLING_REPOSITORY_ID,
            decision_id=BILLING_DECISION_ID, bank_id=BILLING_BANK_ID, ingestion_status="pending",
        ))
    if session.get(PullRequest, WAREHOUSE_PR_ID) is None:
        session.add(PullRequest(
            id=WAREHOUSE_PR_ID, repository_id=WAREHOUSE_REPOSITORY_ID, number=18,
            title="Prevent concurrent stock over-allocation",
            description="Synthetic historical warehouse-service review.",
            diff_text=WAREHOUSE_PR_DIFF, created_at=datetime(2026, 10, 20, tzinfo=timezone.utc),
        ))
    if session.get(PullRequest, WAREHOUSE_CANDIDATE_PR_ID) is None:
        session.add(PullRequest(
            id=WAREHOUSE_CANDIDATE_PR_ID, repository_id=WAREHOUSE_REPOSITORY_ID, number=47,
            title="Add stock allocation endpoint",
            description="Synthetic held-out stock allocation candidate.",
            diff_text=WAREHOUSE_CANDIDATE_PR_DIFF, created_at=datetime(2026, 10, 28, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(Decision, WAREHOUSE_DECISION_ID) is None:
        session.add(Decision(
            id=WAREHOUSE_DECISION_ID, repository_id=WAREHOUSE_REPOSITORY_ID,
            source_pr_id=WAREHOUSE_PR_ID, title="Stock reservations must be atomic",
            rule_text="Reserve stock with a conditional atomic decrement that checks available quantity.",
            rationale="Concurrent allocations can otherwise reserve the same stock twice.",
            scope_json=json.dumps({"paths": ["src/inventory/**"], "operations": ["stock reservations"]}, sort_keys=True),
            authority="reviewer_confirmed", status="active",
            effective_at=datetime(2026, 10, 20, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(MemoryDocument, WAREHOUSE_DOCUMENT_ID) is None:
        session.add(MemoryDocument(
            document_id=WAREHOUSE_DOCUMENT_ID, repository_id=WAREHOUSE_REPOSITORY_ID,
            decision_id=WAREHOUSE_DECISION_ID, bank_id=WAREHOUSE_BANK_ID, ingestion_status="pending",
        ))
    if session.get(PullRequest, NOTIFICATIONS_PR_ID) is None:
        session.add(PullRequest(
            id=NOTIFICATIONS_PR_ID, repository_id=NOTIFICATIONS_REPOSITORY_ID, number=21,
            title="Persist delivery events with notification state",
            description="Synthetic historical notifications-service review.",
            diff_text=NOTIFICATIONS_PR_DIFF, created_at=datetime(2026, 10, 21, tzinfo=timezone.utc),
        ))
    if session.get(PullRequest, NOTIFICATIONS_CANDIDATE_PR_ID) is None:
        session.add(PullRequest(
            id=NOTIFICATIONS_CANDIDATE_PR_ID, repository_id=NOTIFICATIONS_REPOSITORY_ID, number=56,
            title="Issue receipt notifications", description="Synthetic held-out receipt candidate.",
            diff_text=NOTIFICATIONS_CANDIDATE_PR_DIFF, created_at=datetime(2026, 10, 29, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(Decision, NOTIFICATIONS_DECISION_ID) is None:
        session.add(Decision(
            id=NOTIFICATIONS_DECISION_ID, repository_id=NOTIFICATIONS_REPOSITORY_ID,
            source_pr_id=NOTIFICATIONS_PR_ID, title="Delivery events require a transactional outbox",
            rule_text="Write delivery events to the notification outbox in the same transaction as the business state.",
            rationale="Publishing before commit can deliver notifications for rolled-back records or lose events on failure.",
            scope_json=json.dumps({"paths": ["src/notifications/**"], "operations": ["notification delivery"]}, sort_keys=True),
            authority="reviewer_confirmed", status="active",
            effective_at=datetime(2026, 10, 21, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(MemoryDocument, NOTIFICATIONS_DOCUMENT_ID) is None:
        session.add(MemoryDocument(
            document_id=NOTIFICATIONS_DOCUMENT_ID, repository_id=NOTIFICATIONS_REPOSITORY_ID,
            decision_id=NOTIFICATIONS_DECISION_ID, bank_id=NOTIFICATIONS_BANK_ID, ingestion_status="pending",
        ))
    if session.get(PullRequest, ACCESS_PR_ID) is None:
        session.add(PullRequest(
            id=ACCESS_PR_ID, repository_id=ACCESS_REPOSITORY_ID, number=30,
            title="Refresh authorization after role revocation",
            description="Synthetic historical access-service review.",
            diff_text=ACCESS_PR_DIFF, created_at=datetime(2026, 10, 22, tzinfo=timezone.utc),
        ))
    if session.get(PullRequest, ACCESS_CANDIDATE_PR_ID) is None:
        session.add(PullRequest(
            id=ACCESS_CANDIDATE_PR_ID, repository_id=ACCESS_REPOSITORY_ID, number=64,
            title="Remove a user permission", description="Synthetic held-out access candidate.",
            diff_text=ACCESS_CANDIDATE_PR_DIFF, created_at=datetime(2026, 10, 30, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(Decision, ACCESS_DECISION_ID) is None:
        session.add(Decision(
            id=ACCESS_DECISION_ID, repository_id=ACCESS_REPOSITORY_ID, source_pr_id=ACCESS_PR_ID,
            title="Permission changes invalidate authorization cache",
            rule_text="Invalidate the user's authorization cache after changing permissions.",
            rationale="Cached grants can continue to authorize access after a permission is removed.",
            scope_json=json.dumps({"paths": ["src/permissions/**"], "operations": ["permission changes"]}, sort_keys=True),
            authority="reviewer_confirmed", status="active",
            effective_at=datetime(2026, 10, 22, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(MemoryDocument, ACCESS_DOCUMENT_ID) is None:
        session.add(MemoryDocument(
            document_id=ACCESS_DOCUMENT_ID, repository_id=ACCESS_REPOSITORY_ID,
            decision_id=ACCESS_DECISION_ID, bank_id=ACCESS_BANK_ID, ingestion_status="pending",
        ))
    if session.get(PullRequest, PAYMENTS_PR_ID) is None:
        session.add(PullRequest(
            id=PAYMENTS_PR_ID, repository_id=PAYMENTS_REPOSITORY_ID, number=24,
            title="Preserve capture request identity", description="Synthetic historical payments review.",
            diff_text=PAYMENTS_PR_DIFF, created_at=datetime(2026, 10, 23, tzinfo=timezone.utc),
        ))
    if session.get(PullRequest, PAYMENTS_CANDIDATE_PR_ID) is None:
        session.add(PullRequest(
            id=PAYMENTS_CANDIDATE_PR_ID, repository_id=PAYMENTS_REPOSITORY_ID, number=61,
            title="Retry a delayed capture", description="Synthetic held-out payments candidate.",
            diff_text=PAYMENTS_CANDIDATE_PR_DIFF, created_at=datetime(2026, 10, 31, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(Decision, PAYMENTS_DECISION_ID) is None:
        session.add(Decision(
            id=PAYMENTS_DECISION_ID, repository_id=PAYMENTS_REPOSITORY_ID, source_pr_id=PAYMENTS_PR_ID,
            title="Capture retries preserve the gateway request key",
            rule_text="Reuse the stored gateway idempotency key for every attempt of the same capture.",
            rationale="A timeout can hide a successful capture; a new key can charge the customer twice.",
            scope_json=json.dumps({"paths": ["src/captures/**"], "operations": ["capture retries"]}, sort_keys=True),
            authority="reviewer_confirmed", status="active",
            effective_at=datetime(2026, 10, 23, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(MemoryDocument, PAYMENTS_DOCUMENT_ID) is None:
        session.add(MemoryDocument(
            document_id=PAYMENTS_DOCUMENT_ID, repository_id=PAYMENTS_REPOSITORY_ID,
            decision_id=PAYMENTS_DECISION_ID, bank_id=PAYMENTS_BANK_ID, ingestion_status="pending",
        ))
    if session.get(PullRequest, LEDGER_PR_ID) is None:
        session.add(PullRequest(
            id=LEDGER_PR_ID, repository_id=LEDGER_REPOSITORY_ID, number=32,
            title="Balance transfer postings", description="Synthetic historical ledger review.",
            diff_text=LEDGER_PR_DIFF, created_at=datetime(2026, 10, 24, tzinfo=timezone.utc),
        ))
    if session.get(PullRequest, LEDGER_CANDIDATE_PR_ID) is None:
        session.add(PullRequest(
            id=LEDGER_CANDIDATE_PR_ID, repository_id=LEDGER_REPOSITORY_ID, number=68,
            title="Add refund postings", description="Synthetic held-out ledger refund candidate.",
            diff_text=LEDGER_CANDIDATE_PR_DIFF, created_at=datetime(2026, 11, 2, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(Decision, LEDGER_DECISION_ID) is None:
        session.add(Decision(
            id=LEDGER_DECISION_ID, repository_id=LEDGER_REPOSITORY_ID, source_pr_id=LEDGER_PR_ID,
            title="Ledger entries must balance atomically",
            rule_text="Use ledger.postBalancedTransfer for paired debit and credit postings.",
            rationale="A partial posting leaves the ledger unbalanced if the second write fails.",
            scope_json=json.dumps({"paths": ["src/ledger/**"], "operations": ["ledger posting"]}, sort_keys=True),
            authority="reviewer_confirmed", status="active",
            effective_at=datetime(2026, 10, 24, tzinfo=timezone.utc),
        ))
    session.flush()
    if session.get(MemoryDocument, LEDGER_DOCUMENT_ID) is None:
        session.add(MemoryDocument(
            document_id=LEDGER_DOCUMENT_ID, repository_id=LEDGER_REPOSITORY_ID,
            decision_id=LEDGER_DECISION_ID, bank_id=LEDGER_BANK_ID, ingestion_status="pending",
        ))
    session.commit()

