# Adapters

The only code that talks to external services (Good Till, Beyonk and any other).

## Read-only, without exception

External inputs are read-only. An adapter here only reads: no create, update, refund or cancel call exists in the code, not even unused or behind a flag. A login request that returns a token is the only POST allowed, where the service requires one.

## Shape

Each service gets its own package with three parts:

- **Interface:** a `Protocol` with the reads the app needs, in the app's own terms and types.
- **Real implementation:** calls the service. Tests never use it.
- **Fake:** same interface, synthetic data only. Tests and previews use it.

## Rules

- Services receive an adapter as an argument; they don't create one.
- Adapters return plain typed values, never the service's raw payload.
- Adapters don't write to the database; `backend/services/` does.
- What an adapter returns carries the source's ID, so processing it twice changes nothing.
- Credentials come from environment variables. They are never logged or committed.
