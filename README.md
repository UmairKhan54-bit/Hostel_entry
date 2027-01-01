# GateFlow — Hostel Gate Management System

Live application: https://umairkhan54-bit.github.io/Hostel_entry/

GateFlow is a browser-based hostel gate operations application. The frontend is hosted on GitHub Pages and uses Firebase Authentication + Cloud Firestore for shared data.

## Current application modules
- Gate desk: resident/visitor lookup, manual identity and safety checks, propositional decision rules, entry, denial and exit recording.
- Residents: directory, room details, active/inactive status and ban controls.
- Visitors: guest registration, host resident, visit date/purpose, approval and presence.
- Dashboard: occupancy, pending approvals, denied events and recent gate activity.
- Gate event register: timestamped records, operator UID, role, decision, reason and warden override marker.
- Policy settings: visiting hours, curfew and crowd threshold.
- Backup: JSON export/import and CSV event export.
- Staff access: Firebase email/password sign-in with admin, warden and gate roles.

## Firebase project
Project ID: `hostel-18fa6`

### Required Firebase Console setup
1. Enable **Authentication → Email/Password**.
2. Add `umairkhan54-bit.github.io` to Authentication authorized domains.
3. Create a Cloud Firestore database in production mode.
4. Publish the exact rules in `firestore.rules` under Firestore → Rules.
5. Create staff users under Authentication → Users. Do not enable public self-registration.
6. For each user, create a Firestore document in `staff` with document ID equal to the Firebase Auth UID. Fields:
   - `active`: Boolean `true`
   - `role`: string `admin`, `warden`, or `gate`
   - `displayName`: staff display name
7. Sign in to the deployed application. An administrator or warden can migrate the earlier `hostelSystem/main` prototype record into the normalized collections on first sign-in.

### Firestore collections
- `staff/{uid}`: administrator-provisioned staff role and active flag.
- `residents/{residentId}`: resident records.
- `visitors/{visitorId}`: visitor and approval records.
- `gateEvents/{eventId}`: append-only gate event history.
- `hostelConfig/main`: hostel gate policy.
- `hostelSystem/main`: legacy migration source, read-only after rules are published.

### Roles
- **admin:** full administration, staff provisioning in Firebase Console, resident/visitor management, policy changes, warden override.
- **warden:** resident/visitor management, visitor approvals, policy changes, warden override.
- **gate:** gate decisions, visitor registration, presence updates and gate event creation. No resident directory administration or policy changes.

## Important limitations and safety
This is a functional cloud-backed prototype, not a certified physical access-control product. GateFlow does not scan CNIC/passports, validate identity documents against government databases, operate a physical gate/turnstile, or independently detect crowding. Staff must physically verify identity and safety conditions. Do not store full CNIC/passport numbers, document scans or sensitive medical information; visitor records retain only the last four identity digits as a reference.

Firestore rules provide client-side authorization, but this frontend does not yet have server-side Cloud Functions for trusted transactions, tamper-proof staff administration, automated backups, or sophisticated conflict resolution. The browser app currently synchronizes normalized records and event documents; concurrent edits to the same resident or visitor may require operational coordination. Before relying on it for real hostel security, complete a security review, implement scheduled Firestore exports, server-side validation and transactional entry/exit handling, define a retention policy, and conduct live multi-device tests.

GitHub Pages is static hosting; Firebase supplies the backend. The Firebase web API key is public client configuration, not a secret. Protect data with Authentication and the published Firestore rules. Never deploy permissive public Firestore rules.

## Academic logic component
The repository also contains the propositional logic checker, UCI Occupancy Detection dataset preparation, test suite and short report:
- `hostel_checker.py`
- `prepare_dataset.py`
- `tests/`
- `docs/PROJECT_REPORT.md`

Run locally with Python 3.10+:
```bash
python -m unittest discover -s tests -v
python hostel_checker.py --all
python hostel_checker.py --consistency
python prepare_dataset.py
```

Dataset source: https://archive.ics.uci.edu/dataset/357/occupancy+detection
