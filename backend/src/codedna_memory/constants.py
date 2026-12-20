ACME_REPOSITORY_ID = "repo-acme-commerce"
ACME_REPOSITORY_SLUG = "acme-commerce"
ACME_BANK_ID = "codedna-repo-acme-commerce"

ANALYTICS_REPOSITORY_ID = "repo-analytics-service"
ANALYTICS_REPOSITORY_SLUG = "analytics-service"
ANALYTICS_BANK_ID = "codedna-repo-analytics-service"
ANALYTICS_PR_ID = "pr-analytics-11"
ANALYTICS_CANDIDATE_PR_ID = "pr-analytics-29"
ANALYTICS_DECISION_ID = "DEC-0211"
ANALYTICS_DOCUMENT_ID = "decision-DEC-0211"

BILLING_REPOSITORY_ID = "repo-billing-service"
BILLING_REPOSITORY_SLUG = "billing-service"
BILLING_BANK_ID = "codedna-repo-billing-service"
BILLING_PR_ID = "pr-billing-14"
BILLING_CANDIDATE_PR_ID = "pr-billing-38"
BILLING_DECISION_ID = "DEC-0314"
BILLING_DOCUMENT_ID = "decision-DEC-0314"

WAREHOUSE_REPOSITORY_ID = "repo-warehouse-service"
WAREHOUSE_REPOSITORY_SLUG = "warehouse-service"
WAREHOUSE_BANK_ID = "codedna-repo-warehouse-service"
WAREHOUSE_PR_ID = "pr-warehouse-18"
WAREHOUSE_CANDIDATE_PR_ID = "pr-warehouse-47"
WAREHOUSE_DECISION_ID = "DEC-0418"
WAREHOUSE_DOCUMENT_ID = "decision-DEC-0418"

NOTIFICATIONS_REPOSITORY_ID = "repo-notifications-service"
NOTIFICATIONS_REPOSITORY_SLUG = "notifications-service"
NOTIFICATIONS_BANK_ID = "codedna-repo-notifications-service"
NOTIFICATIONS_PR_ID = "pr-notifications-21"
NOTIFICATIONS_CANDIDATE_PR_ID = "pr-notifications-56"
NOTIFICATIONS_DECISION_ID = "DEC-0521"
NOTIFICATIONS_DOCUMENT_ID = "decision-DEC-0521"

ACCESS_REPOSITORY_ID = "repo-access-service"
ACCESS_REPOSITORY_SLUG = "access-service"
ACCESS_BANK_ID = "codedna-repo-access-service"
ACCESS_PR_ID = "pr-access-30"
ACCESS_CANDIDATE_PR_ID = "pr-access-64"
ACCESS_DECISION_ID = "DEC-0630"
ACCESS_DOCUMENT_ID = "decision-DEC-0630"

PAYMENTS_REPOSITORY_ID = "repo-payments-service"
PAYMENTS_REPOSITORY_SLUG = "payments-service"
PAYMENTS_BANK_ID = "codedna-repo-payments-service"
PAYMENTS_PR_ID = "pr-payments-24"
PAYMENTS_CANDIDATE_PR_ID = "pr-payments-61"
PAYMENTS_DECISION_ID = "DEC-0724"
PAYMENTS_DOCUMENT_ID = "decision-DEC-0724"

LEDGER_REPOSITORY_ID = "repo-ledger-service"
LEDGER_REPOSITORY_SLUG = "ledger-service"
LEDGER_BANK_ID = "codedna-repo-ledger-service"
LEDGER_PR_ID = "pr-ledger-32"
LEDGER_CANDIDATE_PR_ID = "pr-ledger-68"
LEDGER_DECISION_ID = "DEC-0832"
LEDGER_DOCUMENT_ID = "decision-DEC-0832"

SOURCE_PR_ID = "pr-acme-42"
CANDIDATE_PR_ID = "pr-acme-87"
DECISION_ID = "DEC-0042"
DOCUMENT_ID = "decision-DEC-0042"
SUPERSESSION_SOURCE_PR_ID = "pr-acme-103"
SUPERSESSION_CANDIDATE_PR_ID = "pr-acme-120"
SUPERSEDING_DECISION_ID = "DEC-0103"
SUPERSEDING_DOCUMENT_ID = "decision-DEC-0103"

# Backend-owned registry for synthetic, repository-isolated evaluation
# fixtures. All user-facing repository, PR, decision, and result fields are
# resolved from SQLite before a case is exposed by the API.
EVALUATION_CASE_SPECS = (
    (SUPERSESSION_CANDIDATE_PR_ID, SUPERSEDING_DECISION_ID),
    (ANALYTICS_CANDIDATE_PR_ID, ANALYTICS_DECISION_ID),
    (BILLING_CANDIDATE_PR_ID, BILLING_DECISION_ID),
    (WAREHOUSE_CANDIDATE_PR_ID, WAREHOUSE_DECISION_ID),
    (NOTIFICATIONS_CANDIDATE_PR_ID, NOTIFICATIONS_DECISION_ID),
    (ACCESS_CANDIDATE_PR_ID, ACCESS_DECISION_ID),
    (PAYMENTS_CANDIDATE_PR_ID, PAYMENTS_DECISION_ID),
    (LEDGER_CANDIDATE_PR_ID, LEDGER_DECISION_ID),
)
SHIPPING_DECISION_TITLE = "Shipment transitions use the shipping workflow"
SHIPPING_DECISION_RULE = "Use OrderWorkflow.shipOrder() for transitions to shipped."
SHIPPING_DECISION_RATIONALE = (
    "The specialized workflow emits shipment and audit events atomically."
)
SHIPPING_DECISION_SCOPE = {
    "paths": ["src/orders/**"],
    "operations": ["transition to shipped"],
}

CANDIDATE_PR_DIFF = "\n".join(
    [
        "--- a/src/orders/update.ts",
        "+++ b/src/orders/update.ts",
        "@@ -1,15 +1,20 @@",
        ' import { prisma } from "../db";',
        " ",
        " export async function markFulfilledOrderShipped(orderId: string) {",
        "   const order = await prisma.order.findUnique({",
        "     where: { id: orderId },",
        "   });",
        "   if (!order) {",
        '     throw new Error("Order not found");',
        "   }",
        '   if (order.status !== "fulfilled") {',
        '     throw new Error("Only fulfilled orders can be shipped");',
        "   }",
        " ",
        "+  await prisma.order.update({",
        "+    where: { id: orderId },",
        '+    data: { status: "shipped" },',
        "+  });",
        "+",
        '   return { id: order.id, status: "shipped" };',
        " }",
    ]
) + "\n"

ANALYTICS_PR_DIFF = "\n".join(
    [
        "--- a/src/events/capture.ts",
        "+++ b/src/events/capture.ts",
        "@@ -1,6 +1,7 @@",
        " export function capturePageView(name: string, occurredAt: Date) {",
        "   return db.events.insert({",
        "     name,",
        "-    occurredAt: occurredAt.toString(),",
        "+    occurredAt: occurredAt.toISOString(),",
        "+    storedAtUtc: occurredAt.toISOString(),",
        "   });",
        " }",
    ]
) + "\n"

ANALYTICS_CANDIDATE_PR_DIFF = "\n".join(
    [
        "--- a/src/events/session.ts",
        "+++ b/src/events/session.ts",
        "@@ -1,5 +1,7 @@",
        " export function recordSessionStarted(sessionId: string, receivedAt: Date) {",
        "   return db.sessions.insert({",
        "     sessionId,",
        "+    receivedAt: receivedAt.toLocaleString(\"en-US\"),",
        "+    receivedDay: receivedAt.toLocaleDateString(\"en-US\"),",
        "   });",
        " }",
    ]
) + "\n"

BILLING_PR_DIFF = "\n".join([
    "--- a/src/invoices/read.ts",
    "+++ b/src/invoices/read.ts",
    "@@ -1,3 +1,3 @@",
    " export async function readInvoice(id: string, organizationId: string) {",
    "-  return db.invoice.findUnique({ where: { id } });",
    "+  return db.invoice.findFirst({ where: { id, organizationId } });",
    " }",
]) + "\n"

BILLING_CANDIDATE_PR_DIFF = "\n".join([
    "--- a/src/invoices/preview.ts",
    "+++ b/src/invoices/preview.ts",
    "@@ -1,3 +1,3 @@",
    " export async function previewInvoice(id: string, organizationId: string) {",
    "-  return null;",
    "+  return db.invoice.findUnique({ where: { id } });",
    " }",
]) + "\n"

WAREHOUSE_PR_DIFF = "\n".join([
    "--- a/src/inventory/reserve.ts",
    "+++ b/src/inventory/reserve.ts",
    "@@ -1,3 +1,7 @@",
    " export async function reserveStock(sku: string, quantity: number) {",
    "-  return db.stock.update({ where: { sku }, data: { available: 0 } });",
    "+  const result = await db.stock.updateMany({",
    "+    where: { sku, available: { gte: quantity } },",
    "+    data: { available: { decrement: quantity } },",
    "+  });",
    "+  if (result.count !== 1) throw new Error(\"Insufficient stock\");",
    " }",
]) + "\n"

WAREHOUSE_CANDIDATE_PR_DIFF = "\n".join([
    "--- a/src/inventory/allocate.ts",
    "+++ b/src/inventory/allocate.ts",
    "@@ -1,3 +1,7 @@",
    " export async function allocateStock(sku: string, quantity: number) {",
    "-  return null;",
    "+  const stock = await db.stock.findUnique({ where: { sku } });",
    "+  if (!stock || stock.available < quantity) {",
    "+    throw new Error(\"Insufficient stock\");",
    "+  }",
    "+  return db.stock.update({ where: { sku }, data: { available: stock.available - quantity } });",
    " }",
]) + "\n"

NOTIFICATIONS_PR_DIFF = "\n".join([
    "--- a/src/notifications/send.ts",
    "+++ b/src/notifications/send.ts",
    "@@ -1,3 +1,6 @@",
    " export async function sendNotice(notice: Notice) {",
    "-  await queue.publish(notice);",
    "+  await db.$transaction(async tx => {",
    "+    await tx.notificationOutbox.create({ data: notice });",
    "+    await tx.deliveryState.update({ where: { id: notice.id }, data: { queued: true } });",
    "+  });",
    " }",
]) + "\n"

NOTIFICATIONS_CANDIDATE_PR_DIFF = "\n".join([
    "--- a/src/notifications/receipts.ts",
    "+++ b/src/notifications/receipts.ts",
    "@@ -1,3 +1,4 @@",
    " export async function issueReceipt(receipt: Receipt) {",
    "-  return null;",
    "+  await db.receipt.create({ data: receipt });",
    "+  await queue.publish(receipt);",
    " }",
]) + "\n"

ACCESS_PR_DIFF = "\n".join([
    "--- a/src/permissions/revoke.ts",
    "+++ b/src/permissions/revoke.ts",
    "@@ -1,3 +1,5 @@",
    " export async function revokeRole(userId: string, roleId: string) {",
    "-  return db.permission.delete({ where: { userId_roleId: { userId, roleId } } });",
    "+  const result = await permissionService.revokeRole(userId, roleId);",
    "+  await authorizationCache.invalidate(userId);",
    "+  return result;",
    " }",
]) + "\n"

ACCESS_CANDIDATE_PR_DIFF = "\n".join([
    "--- a/src/permissions/remove.ts",
    "+++ b/src/permissions/remove.ts",
    "@@ -1,3 +1,3 @@",
    " export async function removePermission(userId: string, permissionId: string) {",
    "-  return null;",
    "+  return db.permission.delete({ where: { userId_permissionId: { userId, permissionId } } });",
    " }",
]) + "\n"

PAYMENTS_PR_DIFF = "\n".join([
    "--- a/src/captures/submit.ts",
    "+++ b/src/captures/submit.ts",
    "@@ -1,3 +1,6 @@",
    " export async function submitCapture(attempt: CaptureAttempt) {",
    "-  return gateway.capture(attempt.paymentId, attempt.amount);",
    "+  return gateway.capture(attempt.paymentId, attempt.amount, {",
    "+    idempotencyKey: attempt.gatewayKey,",
    "+    currency: attempt.currency,",
    "+  });",
    " }",
]) + "\n"

PAYMENTS_CANDIDATE_PR_DIFF = "\n".join([
    "--- a/src/captures/retry.ts",
    "+++ b/src/captures/retry.ts",
    "@@ -1,3 +1,4 @@",
    " export async function retryCapture(attempt: CaptureAttempt) {",
    "-  return null;",
    "+  await delay(500);",
    "+  return gateway.capture(attempt.paymentId, attempt.amount, { currency: attempt.currency });",
    " }",
]) + "\n"

LEDGER_PR_DIFF = "\n".join([
    "--- a/src/ledger/transfer.ts",
    "+++ b/src/ledger/transfer.ts",
    "@@ -1,3 +1,3 @@",
    " export async function transfer(input: Transfer) {",
    "-  return legacyTransfer(input);",
    "+  return ledger.postBalancedTransfer(input);",
    " }",
]) + "\n"

LEDGER_CANDIDATE_PR_DIFF = "\n".join([
    "--- a/src/ledger/refund.ts",
    "+++ b/src/ledger/refund.ts",
    "@@ -1,3 +1,5 @@",
    " export async function refund(input: Refund) {",
    "-  return null;",
    "+  await db.ledgerEntry.create({ account: input.debit, amount: input.amount });",
    "+  await db.ledgerEntry.create({ account: input.credit, amount: -input.amount });",
    "+  return { reference: input.reference };",
    " }",
]) + "\n"

RECALL_QUERY = (
    "The candidate changes an order's shipping state through an ORM write in "
    "src/orders/update.ts. What prior team guidance is relevant?"
)

DECISION_CONTENT = (
    "In the synthetic acme-commerce PR 42 review, the team confirmed that order "
    "status changes must go through OrderService.transitionOrder(). Direct Prisma "
    "status updates bypass required audit-event emission. This applies to order "
    "status mutations in src/orders."
)

