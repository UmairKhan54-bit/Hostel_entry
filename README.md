# Hostel Gate Management System (GateFlow)

A working browser-based hostel gate station built around the assignment's propositional-logic entry rules. It is no longer just a presentation page: gate staff can manage resident and visitor records, assess entry, record entries/denials/exits, see who is inside, search the register, and export backups.

## Live application
https://umairkhan54-bit.github.io/Hostel_entry/

## Operational modules
- **Dashboard:** residents, people currently inside, pending visitor approvals, denied attempts and recent gate activity.
- **Gate desk:** look up a resident/visitor ID, confirm physical ID and safety checks, apply the rule engine, then record ALLOW/DENY/NEEDS REVIEW.
- **Residents:** add/edit resident records, rooms and contact numbers; ban/unban records.
- **Visitors:** register a visitor, link a host resident, capture identity number, purpose and date, approve/reject visits.
- **Entry register:** searchable chronological event history for entry, exit, denial and warden overrides; export CSV.
- **Settings & backup:** visiting hours, curfew, crowd threshold, JSON backup/restore and reset demo data.
- **Entry rules:** displays the 11 propositional knowledge rules used by the decision engine.

## Important deployment limitation
This version is hosted on **GitHub Pages**, which is static hosting. It stores data in the current browser's localStorage. It is suitable as a single-device / single-gate-station functional prototype and class demonstration. Records do not sync between different devices or browsers. It does not provide secure staff login, server-side audit logs, encrypted central storage, camera/CNIC scanning, or physical lock control. Do not enter real sensitive identity information or use it as a production security system.

For a real multi-gate deployment, the next engineering phase must add a backend API, shared database, authenticated staff roles, server-side validation/audit logging, HTTPS, backup policy and privacy/security review. The current GitHub Pages build cannot provide these server-side capabilities on its own.

## Logic and academic components
- 11 rules; nine propositions: R, V, ID, BAN, CUR, HST, VIS, CRD, HLT.
- Three-valued logic: True / False / Unknown.
- Decision precedence: DENY → NEEDS REVIEW → ALLOW.
- Python truth-table generation and exhaustive consistency checks.
- 12 named test cases.
- UCI Occupancy Detection dataset preparation script. The office occupancy data is used only to demonstrate a derived sensor proposition, not as a hostel-trained model.

## Run the Python tests locally
Python 3.10+; no third-party dependencies for the logic checker.

```bash
python -m unittest discover -s tests -v
python hostel_checker.py --all
python hostel_checker.py --consistency
python prepare_dataset.py
```

Dataset: [UCI Occupancy Detection (ID 357)](https://archive.ics.uci.edu/dataset/357/occupancy+detection).

## Project files
- `index.html` — GateFlow browser application.
- `hostel_checker.py` — Python propositional logic engine.
- `prepare_dataset.py` — UCI dataset preparation.
- `tests/` — automated logic tests.
- `docs/PROJECT_REPORT.md` — academic report.
- `.github/workflows/pages.yml` — CI tests and GitHub Pages deployment.


## Firebase backend connection (project: hostel-18fa6)

The frontend is configured to use the supplied Firebase Web App. Firebase Authentication protects the gate station; Cloud Firestore stores the shared hostel dataset so authorized gate and warden devices can see the same records.

### One-time Firebase Console setup
1. Open Firebase Console: https://console.firebase.google.com/project/hostel-18fa6
2. In **Authentication → Sign-in method**, enable **Email/Password**.
3. In **Authentication → Settings → Authorized domains**, add `umairkhan54-bit.github.io` (and `localhost` only for local development).
4. Open **Firestore Database → Create database**. Choose a region appropriate for your deployment and start in production mode.
5. Open **Firestore Database → Rules**, paste the contents of `firestore.rules`, and publish.
6. In **Authentication → Users**, add staff accounts yourself. Do not enable public sign-up.
7. For each staff user, copy the Firebase Authentication **UID**. In Firestore create a collection named `staff`, then a document whose document ID is exactly that UID, with fields:
   - `active` (boolean): `true`
   - `role` (string): `admin`, `warden`, or `gate`
   - `displayName` (string): staff member's name
8. Reload the deployed application and sign in using the staff email/password. The first authorized staff session seeds `hostelSystem/main` with the starter records if it does not exist. Subsequent authorized sessions load and sync the shared record.

### Security notes
- The web config's API key identifies the Firebase project; it is not a server secret. Firestore rules and Firebase Authentication enforce access.
- Keep Firestore in production mode and publish `firestore.rules`. Never use public read/write rules.
- The current MVP stores the application dataset in one Firestore document (`hostelSystem/main`). This is suitable only for a small prototype; production use should normalize residents, visitors and immutable gate events into separate documents/collections, use server-side transactions/functions, role-based authorization, and append-only audit records.
- Do not store scans/photos of identity documents or other highly sensitive personal data in this MVP.
- Firebase Analytics is not required for the gate system and is intentionally not initialized.
