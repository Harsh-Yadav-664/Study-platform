# Deploying LogicForge

The order below is the order to do it in. Each step says what to click or run and which env vars it gives you. Every variable is described in `.env.example`.

A production server checks its settings when it starts (`src/server/env.ts`). If a required one is missing or wrong, it serves no pages (every request gets an error) and lists every problem in the logs. Optional features that are half set up (a Google id without its secret, an AI provider without a key) count as problems too.

Commands are shown for PowerShell and bash where they differ.

---

## (a) Hosting on Vercel

1. Pick a plan. **Hobby is for non-commercial use only.** A site that takes payments or is run as a business needs **Pro** (per member per month). Start on Hobby while it's private testing, move to Pro before launch.
2. vercel.com, "Add New Project", import the GitHub repo. Framework: Next.js (found by itself).
   - Install command: `npm ci`
   - Build command: `npm run build` (the default)
   - Node.js version (Settings, General): 22.x
3. Settings, Environment Variables. Add these for **Production** (and Preview if you use preview deploys, with a separate database):
   - `DATABASE_URL`, `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL` (required, steps b and c)
   - `JUDGE0_URL`, `JUDGE0_AUTH_TOKEN`, `JUDGE0_PYTHON_LANGUAGE_ID`, `JUDGE0_ML_LANGUAGE_ID` (step e)
   - `AI_PROVIDER`, `AI_API_KEY`, `AI_DAILY_LIMIT` (step f, optional)
   - `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` (step d, optional)
   - `RESEND_API_KEY`, `EMAIL_FROM` (step g, optional)
   - Sentry vars (step h, optional)
   - Don't set `LOGICFORGE_LOCAL_JUDGE` or `LOGICFORGE_LOCAL_DEMO`. Vercel is detected by itself, so the local code runner stays off.
4. Deploy. Redeploy after every env var change (Deployments, the three dots, Redeploy): Vercel only reads them at deploy time.

Pick the function region near your learners and your database (Settings, Functions, e.g. Mumbai `bom1` for India).

**Rate limits are per server instance.** `src/server/rateLimit.ts` and Better Auth's own limiter keep counts in memory. On Vercel each request can land on a different instance, so the limits are weaker than they look. Before a public launch, move them to a shared store such as Upstash Redis (in the project's stack list). The AI daily limit is safe already: it counts rows in the database.

## (b) Database: Postgres on Neon

1. neon.tech, create a project. The free tier is fine to start. Choose the region closest to your Vercel functions (e.g. AWS Asia Pacific, Mumbai or Singapore).
2. Copy two connection strings from the dashboard ("Connect"):
   - the **pooled** one (host has `-pooler`) for the app: put it in Vercel as `DATABASE_URL`;
   - the **direct** one for migrations.
   Both end in `?sslmode=require`.
3. Create the tables from your computer, using the direct string. PowerShell:

   ```powershell
   $env:DATABASE_URL = "postgresql://...direct-string..."
   npm run db:migrate
   Remove-Item Env:DATABASE_URL
   ```

   bash:

   ```bash
   DATABASE_URL="postgresql://...direct-string..." npm run db:migrate
   ```

4. Run `npm run db:migrate` the same way before deploying any change that adds a file in `drizzle/`. (`LOGICFORGE_AUTO_MIGRATE=1` migrates on start instead, but on serverless several cold starts can race; the manual step is safer.)

Neon's free tier keeps a short restore window. Before real users, check the plan's backup and point-in-time restore window.

## (c) Auth secret and address

1. Make a secret (works in PowerShell and bash, needs Node):

   ```bash
   node -e "console.log(require('crypto').randomBytes(32).toString('base64'))"
   ```

   bash alternative: `openssl rand -base64 32`. Put it in `BETTER_AUTH_SECRET`. Never reuse the one from `.data/auth-secret`; changing it later signs everyone out.
2. `BETTER_AUTH_URL` is the exact public address, https, no trailing slash: `https://yourdomain.com`. Until you have a domain, use the Vercel address (`https://your-project.vercel.app`) and change it in step (i).

## (d) Google sign-in (optional)

1. console.cloud.google.com, create a project.
2. "Google Auth Platform" (APIs and Services, OAuth consent screen): user type External; app name LogicForge; support email; your domain under authorized domains; links to `https://yourdomain.com/privacy` and `https://yourdomain.com/terms`. Scopes: only email, profile, openid.
3. Clients (Credentials), Create OAuth client, type **Web application**:
   - Authorized JavaScript origins: `https://yourdomain.com` (and `http://localhost:3000` for local testing)
   - Authorized redirect URIs: `https://yourdomain.com/api/auth/callback/google` (and `http://localhost:3000/api/auth/callback/google`)
4. Copy the client id and secret into `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`.
5. Publish the app (move it out of "Testing"), or only listed test users can sign in.

The Google button shows only when both variables are set.

## (e) Code runner: Judge0

Graded code never runs on the app server. On a public site anyone could send code, so the local runner (Pyodide on the server) only works for requests to localhost, and is off on Vercel or when `LOGICFORGE_PUBLIC=1`. Production uses Judge0 on its own machine. Without `JUDGE0_URL`, code questions say grading is off; everything else works.

**Self-host (recommended):**

1. A small VM on its own (2 vCPU, 4 GB RAM is enough to start): DigitalOcean, Hetzner, AWS Lightsail, a Google Cloud e2-medium.
2. Follow the Judge0 CE deployment guide in its GitHub repo (`judge0/judge0`, file `CHANGELOG.md` of the latest release, "Deployment procedure"). It runs with Docker Compose. Judge0 needs cgroup v1: on Ubuntu 22.04 and later the guide shows the GRUB line to add (`systemd.unified_cgroup_hierarchy=0`) and a reboot.
3. In `judge0.conf` set `AUTHN_HEADER=X-Auth-Token` and a long random `AUTHN_TOKEN`. Put the same token in `JUDGE0_AUTH_TOKEN`.
4. Put HTTPS in front (Caddy is the shortest: `judge.yourdomain.com { reverse_proxy localhost:2358 }`) and allow only ports 80/443 and SSH in the firewall.
5. `JUDGE0_URL=https://judge.yourdomain.com`.
6. Check the Python version: open `https://judge.yourdomain.com/languages` (with the token header) and find Python. Judge0 CE's "Python (3.8.1)" is id 71. Some exercises may use newer Python features; if exercises fail on the site but pass in `npm run demo`, use a newer Python image (Judge0 Extra CE has one) and set `JUDGE0_PYTHON_LANGUAGE_ID` to its id.
7. The ML track needs a Python with numpy and pandas. Judge0 Extra CE has "Python for ML"; set `JUDGE0_ML_LANGUAGE_ID` to its id from `/languages`. Without it, numpy exercises say so.

**Hosted API:** the Judge0 API on RapidAPI uses `X-RapidAPI-Key` headers, which `src/server/judge/judge0.ts` doesn't send yet. It needs a small code change first. Self-hosting avoids sharing learner code with a third party.

## (f) AI key (optional)

1. Test locally first: README, "Try the AI coach", then `npm run ai:check`.
2. In production, use a **paid** plan for the key (for Gemini: turn on Cloud Billing for the key's project). Free tiers can use what learners send to improve the provider's products, and have low rate limits.
3. Set `AI_PROVIDER`, `AI_API_KEY`, optionally `AI_MODEL`, and `AI_DAILY_LIMIT` (replies per learner per day, default 40). Set a spending cap in the provider's console too.
4. Every AI reply is logged in `coach_messages` with model, tokens and estimated cost (`cost_usd`). For a model the app has no price for, set `AI_PRICE_IN_PER_M` and `AI_PRICE_OUT_PER_M`.
5. Name the provider in the privacy page (`src/app/privacy/page.tsx`).

## (g) Email for password reset (optional)

1. resend.com, sign up, Domains, add your domain (a subdomain like `mail.yourdomain.com` is fine).
2. Add the DNS records it shows (SPF and DKIM TXT records, an MX record) at your domain registrar, then "Verify".
3. API Keys, create one with "Sending access" only. Put it in `RESEND_API_KEY`.
4. `EMAIL_FROM=LogicForge <hello@yourdomain.com>` (an address on the verified domain).
5. Redeploy. "Forgot password?" now shows on the sign-in page. Test it with your own account.

## (h) Sentry error reports (optional)

1. sentry.io, create a project, platform Next.js.
2. Copy the DSN into both `SENTRY_DSN` and `NEXT_PUBLIC_SENTRY_DSN` (a DSN is public by design).
3. For readable stack traces, create an auth token (Settings, Auth Tokens) and set `SENTRY_AUTH_TOKEN`, `SENTRY_ORG`, `SENTRY_PROJECT`. They are used only during the build.
4. Mention Sentry in the privacy page (it is listed there already as "if enabled").

## (i) Domain and HTTPS

1. Buy the domain (any registrar).
2. Vercel, Settings, Domains, add `yourdomain.com` and `www.yourdomain.com`. Add the DNS records Vercel shows at your registrar. HTTPS certificates are automatic.
3. Set `BETTER_AUTH_URL=https://yourdomain.com` (and `NEXT_PUBLIC_SITE_URL` only if the main address is the www one).
4. Update the Google redirect URIs (step d) and the Resend domain (step g) if they used the old address.
5. Redeploy.

The site sends security headers on every page (`next.config.ts`), and HSTS in production. The Content-Security-Policy is report-only for now: open the browser console on a few pages (a lesson with code, a video, the editor); if nothing is reported for a week of real use, rename the header to `Content-Security-Policy` to enforce it.

## (j) Check it

```powershell
Invoke-RestMethod https://yourdomain.com/api/health
```

```bash
curl https://yourdomain.com/api/health
```

Expected:

```json
{ "ok": true, "db": "ok", "ai": "gemini", "judge": "judge0", "version": "0.1.0+abc1234" }
```

- `db: "error"`: check `DATABASE_URL` and that migrations ran (step b).
- `ai: "built-in"`: no AI key is set, or it's half set (the startup log says which).
- `judge: "off"`: `JUDGE0_URL` is not set. `"local"` must never show on a public site.

Then sign up with a test account, take the skill check, submit one code exercise, ask the coach once, and look at the Vercel logs for warnings.

---

## Other hosts

- **Railway or Render:** a normal long-running Node server. Build `npm ci && npm run build`, start `npm start` (it reads `PORT`). Set `LOGICFORGE_PUBLIC=1` and the same env vars. One instance keeps the in-memory rate limits exact; add Redis before scaling out.
- **A VPS:** Node 22, `npm ci && npm run build`, run `npm start` under systemd or pm2, Caddy in front for HTTPS. Set `LOGICFORGE_PUBLIC=1`. Keep Judge0 on a different machine.
- Any host: Neon (or any Postgres) works the same. Run `npm run db:migrate` against it as in step (b).
