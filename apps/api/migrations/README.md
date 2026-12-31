Run `python -m app.core.database` from apps/api against a backed-up target.
The application passes a transaction and connection to Alembic. Revision
0001 adopts the original SQL ledger and 0002 adds report storage. Keep
the original SQL files immutable. Add future Alembic revisions in versions.
Use a tested restore procedure for rollback. Never stamp over an unknown schema.
