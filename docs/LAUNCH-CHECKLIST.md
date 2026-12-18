# Launch checklist

Things only you can do, in order. Details for each are in `docs/DEPLOY.md`.

1. Test the AI coach locally: free Gemini or Groq key in `.env.local`, then `npm run ai:check` (README, "Try the AI coach").
2. Create a Vercel account (Hobby to test; Pro before taking payments or running it as a business).
3. Create a Neon account and a Postgres database near your users; copy the pooled and direct connection strings.
4. Run `npm run db:migrate` against the direct connection string.
5. Generate `BETTER_AUTH_SECRET` and set it, `DATABASE_URL` and `BETTER_AUTH_URL` in Vercel.
6. Rent a small VM and set up Judge0 with HTTPS and an auth token; set `JUDGE0_URL` and `JUDGE0_AUTH_TOKEN`.
7. Check which Python version Judge0 runs and set the Python and ML language ids.
8. Pick the production AI provider on a paid plan, set a spending cap there, and set `AI_PROVIDER`, `AI_API_KEY`, `AI_DAILY_LIMIT`.
9. Buy the domain, add it in Vercel, and update `BETTER_AUTH_URL`.
10. Create the Google OAuth client with the production redirect URI and publish the consent screen (optional).
11. Verify your domain in Resend and set `RESEND_API_KEY` and `EMAIL_FROM` for password reset (optional).
12. Create a Sentry project and set its DSN and build token (optional).
13. Open `/api/health` and check `ok`, `db`, `ai` and `judge`; then sign up, take the check, submit code and ask the coach once.
14. Move rate limiting to a shared store (Upstash Redis) before real traffic on Vercel.
15. Fill the placeholders in `/privacy` and `/terms` (company name, contact email, address, providers, retention periods).
16. Have a lawyer review the privacy policy and terms (India's DPDP Act 2023, plus any country you sell to).
17. Add links to `/privacy` and `/terms` in the site footer (`src/components/home/SiteHeader.tsx`, `SiteFooter`).
18. Watch the browser console for Content-Security-Policy reports for a week, then switch it to enforced.
19. Payments (later): pick a provider (Razorpay for India), set it up with Claude, and add pricing and refund terms to `/terms`.
