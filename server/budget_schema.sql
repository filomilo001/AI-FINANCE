BEGIN;
CREATE TABLE IF NOT EXISTS ai_budget_config(id integer PRIMARY KEY CHECK(id=1), ready boolean NOT NULL DEFAULT false);
INSERT INTO ai_budget_config(id,ready) VALUES(1,false) ON CONFLICT DO NOTHING;
CREATE TABLE IF NOT EXISTS ai_budget_attempts(request_id text PRIMARY KEY, day date NOT NULL, caller text NOT NULL CHECK(caller IN ('team','copilot')));
COMMIT;
-- Keep ready=false until all historical reservations are imported and both callers migrated.
