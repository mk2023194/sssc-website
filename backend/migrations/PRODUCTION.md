# Production migration runbook (Neon)

The existing Neon database already contains the original six application tables. Do not run `flask db init` or an initial create-all migration against this database.

Run these commands from the backend directory in a trusted environment configured with the Render production `DATABASE_URL` and the same production secrets:

1. Confirm the API is connected to the intended Neon production database.
2. Record a Neon restore point/backup before changing the schema.
3. Mark the existing six-table schema as the baseline:

   ```bash
   flask --app app db stamp 0001_baseline
   ```

4. Apply the additive migration:

   ```bash
   flask --app app db upgrade
   ```

5. Verify the migration state:

   ```bash
   flask --app app db current
   ```

   Expected revision: `0002_student_features`.

6. Verify that `saved_listing` and `event_registration` now exist in the public schema, alongside the six existing tables.

The baseline revision is intentionally empty. Stamping it records the existing schema without dropping or recreating tables. Revision `0002_student_features` creates only the two new tables and their foreign-key/unique constraints.

Do not run `flask db downgrade` against production as a routine rollback; revision 0002's downgrade drops the two feature tables and any data saved in them.
