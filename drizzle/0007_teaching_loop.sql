CREATE TABLE "explain_events" (
	"id" text PRIMARY KEY NOT NULL,
	"user_id" text NOT NULL,
	"topic_id" text NOT NULL,
	"style" text NOT NULL,
	"point" integer,
	"source" text NOT NULL,
	"clicked" boolean,
	"created_at" timestamp DEFAULT now() NOT NULL
);
--> statement-breakpoint
CREATE TABLE "teachbacks" (
	"id" text PRIMARY KEY NOT NULL,
	"user_id" text NOT NULL,
	"topic_id" text NOT NULL,
	"covered" integer NOT NULL,
	"total" integer NOT NULL,
	"source" text NOT NULL,
	"created_at" timestamp DEFAULT now() NOT NULL
);
--> statement-breakpoint
ALTER TABLE "attempts" ADD COLUMN "confidence" integer;--> statement-breakpoint
ALTER TABLE "topic_progress" ADD COLUMN "shaky" integer DEFAULT 0 NOT NULL;--> statement-breakpoint
ALTER TABLE "explain_events" ADD CONSTRAINT "explain_events_user_id_user_id_fk" FOREIGN KEY ("user_id") REFERENCES "public"."user"("id") ON DELETE cascade ON UPDATE no action;--> statement-breakpoint
ALTER TABLE "teachbacks" ADD CONSTRAINT "teachbacks_user_id_user_id_fk" FOREIGN KEY ("user_id") REFERENCES "public"."user"("id") ON DELETE cascade ON UPDATE no action;--> statement-breakpoint
CREATE INDEX "explain_events_user_idx" ON "explain_events" USING btree ("user_id","topic_id");--> statement-breakpoint
CREATE INDEX "teachbacks_user_idx" ON "teachbacks" USING btree ("user_id","topic_id");