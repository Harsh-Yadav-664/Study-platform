-- Study plans become one per (user, plan key): a track id ("python", "ai-ml") or "jd".
-- Existing rows were Python plans, so they get plan_key 'python' from the column default.
ALTER TABLE "study_plans" ADD COLUMN "plan_key" text DEFAULT 'python' NOT NULL;--> statement-breakpoint
ALTER TABLE "study_plans" ADD COLUMN "label" text;--> statement-breakpoint
ALTER TABLE "study_plans" ADD COLUMN "topic_ids" jsonb;--> statement-breakpoint
ALTER TABLE "study_plans" DROP CONSTRAINT IF EXISTS "study_plans_pkey";--> statement-breakpoint
ALTER TABLE "study_plans" ADD CONSTRAINT "study_plans_user_id_plan_key_pk" PRIMARY KEY("user_id","plan_key");
