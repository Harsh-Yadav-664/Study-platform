CREATE TABLE "learner_prefs" (
	"user_id" text PRIMARY KEY NOT NULL,
	"focus_track" text,
	"updated_at" timestamp DEFAULT now() NOT NULL
);
--> statement-breakpoint
ALTER TABLE "learner_prefs" ADD CONSTRAINT "learner_prefs_user_id_user_id_fk" FOREIGN KEY ("user_id") REFERENCES "public"."user"("id") ON DELETE cascade ON UPDATE no action;