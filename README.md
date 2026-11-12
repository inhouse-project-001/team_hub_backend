# team-verse
inhouse project to engage new joinees and make them easily traverse through the hierarchy of the organization.

## Database migrations

Models live in individual modules under `app/models/`. Alembic revisions are
ordered by schema dependency; the organization user foreign keys are added
after `users`, `departments`, and `designations` exist.

Set `DATABASE_URL` for the target database, then run:

```powershell
python -m alembic upgrade head
```

To roll back the latest revision, run `python -m alembic downgrade -1`.
Review generated SQL with `python -m alembic upgrade head --sql` before applying
changes to a production database, and take a backup before production upgrades.
