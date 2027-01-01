# Data model
- Fixture: fixed ID, revision, label, metre units and immutable original element tuples; each element has category and synthetic completeness flags for identity, classification and quantity.
- Session: immutable explicit grant IDs (at most two), bounded audit deque (128), monotonically increasing event sequence; cleared at service exit.
- Query: exact operation, project ID and revision for project queries; list/audit have no scope fields; no code, port or nondefault timeout.
- Result: `synthetic: true`, operation, granted identity/revision where applicable, fixed result values. Audit records allowlisted operation or `unknown`, allowed/denied status, sequence; no input strings or identities. No persistent writes.
