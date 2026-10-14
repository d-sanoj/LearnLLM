"""A small help centre for two tenants, used by tests, evaluations and the demo."""

HELP_CENTRE: dict[str, dict[str, str]] = {
    "acme": {
        "help/refunds.md": """# Refunds

## Refund timing
Refunds are issued to the original payment method within 5 business days after we approve them. Bank processing can add 2-3 days.

## Duplicate charges
If you were charged twice for the same order, the duplicate charge is usually an authorisation hold that disappears within 72 hours. If it remains after 72 hours, contact support with your order number.
""",
        "help/shipping.md": """# Shipping

## Delivery times
Standard delivery takes 3-5 business days. Express delivery takes 1-2 business days.

## Tracking a parcel
Track your parcel from the Orders page using the tracking link in your confirmation email.
""",
        "help/account.md": """# Account

## Password reset
To reset your password, choose Forgot password on the sign-in page and follow the link we email you. The link expires after 30 minutes.

## Two-factor authentication
Enable two-factor authentication under Settings > Security using an authenticator app.
""",
        "help/errors.md": """# Error codes

## Error E-1042
Error E-1042 means your card was declined by the bank. Try another card or contact your bank.

## Error E-2210
Error E-2210 appears when an upload is larger than 25 MB. Compress the file or split it into parts.
""",
        "help/plans.md": """# Plans and billing

## Pro plan
The Pro plan costs $12 per month and includes unlimited projects and priority support.

## Cancelling a subscription
You can cancel your subscription at any time from Settings > Billing. You keep access until the end of the billing period.
""",
        "help/app.md": """# Mobile app

## App crashes
If the mobile app crashes on start, update it to the latest version and restart your phone. Clearing the app cache also helps.
""",
    },
    "globex": {
        "help/refunds.md": """# Refunds

## Refund timing
Globex refunds are processed within 10 business days by our finance team.
""",
    },
}
