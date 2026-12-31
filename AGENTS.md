## Setup
- Activate virtual environment '.\entorno\Scripts\activate'
- install libraries 'pip install -r requiriments.txt'
- init server 'python main.py'
- run test 'python -m pytest '

## Rules
- Reuse existing models, services and utilities before creating new ones.
- Avoid duplicated business logic.
- Separation of concerns
- Business rules belong in use cases.
- Repository implementations handle persistence only.
- Depend on abstractions, not implementations.

## Architecture
- Pattern: hexagonal
- Stack: Python, FastApi, Turso, Supabase Storage

## Structure
- domain/entities/: business entities
- domain/repositories/: repository contracts
- application/use_cases/: business workflows
- infrastructure/: database and external services implementations
- adapters/: API and integration entry points
- shared/security/: authentication and permissions
- scripts/: standalone maintenance scripts

## Important
- Search existing implementations before creating new code.
- Prefer modifying existing files over creating new abstractions.
- Preserve backward compatibility unless explicitly requested.
- Never modify financial calculations without explicit request.
- Always start respond with "Agents.md readed" at the start
- Check with tests if others endpoints work correctly