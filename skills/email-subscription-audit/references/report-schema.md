# Report schema

## Normalised audit JSON

The optional report builder accepts:

```json
{
  "audit": {
    "account": "optional label",
    "folder": "Inbox",
    "folder_id": "optional stable identifier",
    "start_date": "2026-09-29",
    "end_date": "2026-11-29",
    "timezone": "Europe/London",
    "pages_scanned": 26,
    "pagination_complete": true,
    "pagination_gaps": [],
    "duplicates_removed": 0,
    "limitations": []
  },
  "messages": [
    {
      "id": "stable-message-id",
      "received_at": "2026-11-29T08:04:00Z",
      "folder_verified": true,
      "sender_name": "Example",
      "sender_email": "news@example.com",
      "subject": "Example issue",
      "stream_key": "example-newsletter",
      "stream_name": "Example Newsletter",
      "classification": "subscription",
      "category": "Newsletter",
      "platform": "Example platform",
      "unsubscribe_methods": ["https-one-click", "mailto"],
      "header_verified": true,
      "preference_center": false,
      "confidence": "high",
      "action_status": "",
      "notes": ""
    }
  ]
}
```

Allowed classifications:

- `subscription`
- `optional-service`
- `operational`
- `suspicious`
- `prior-action`
- `other`

Allowed unsubscribe methods:

- `https-one-click`
- `https`
- `mailto`
- `preference-centre`
- `footer-link`
- `unknown`

Do not put raw unsubscribe targets anywhere in this structure.

## Review row

Each consolidated row should contain:

1. Subscription/list.
2. Decision.
3. Category.
4. Observed messages.
5. Average per week.
6. Latest received timestamp.
7. Latest subject.
8. Sender names.
9. Sender addresses.
10. Platform.
11. Unsubscribe methods.
12. Header verified.
13. Preference centre.
14. Confidence.
15. Action status when applicable.
16. Evidence/notes.
17. Evidence message ID.

## Coverage controls

Report:

- requested and effective time bounds;
- folder and account;
- pages scanned;
- pagination completion and gaps;
- returned messages;
- unique messages;
- duplicates removed;
- time and folder mismatches;
- header samples and method counts;
- classification totals;
- limitations.

The counts across review, operational, suspicious, prior-action, and other outputs must reconcile to the sanitised inventory.

