import type { Metadata } from "next";
import { LegalPage, type LegalSection } from "@/components/legal/LegalPage";
import { getServerSession } from "@/server/auth";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Privacy policy (draft) | LogicForge",
  description: "What LogicForge stores, why, who else sees it, and how to have it deleted.",
};

const SECTIONS: LegalSection[] = [
  {
    title: "Who we are",
    body: [
      "LogicForge is run by [Company name], [Address]. For anything about your data, write to [Contact email].",
    ],
  },
  {
    title: "What we store",
    body: [
      "Your account: your email, your name if you give one, and a scrambled copy of your password (we can't read it). If you sign in with Google, we get your name, email and profile picture from Google. If you start without an account, we make a guest account with no email.",
      "Your learning: which topics you've studied, your answers and code on exercises and checks, your scores, mistakes and review schedule, and your study plans. We need this to fit lessons to you.",
      "Coach messages: what you ask the coach and its replies, with the model name and how many tokens it used, so we can keep costs in check.",
      "Daily challenge, timed tests and certificates: your daily streak, your answers and scores on timed tests, and the certificates you earn. A certificate's verify page is public to anyone with its link and shows only the name on your account, the subject, the result band and the date.",
      "Job ads you paste into the job plan are read once to match skills and are never stored or sent to an AI.",
      "Server logs: your IP address and browser details may appear in our host's logs for security and debugging.",
    ],
  },
  {
    title: "The AI coach",
    body: [
      "If the site has an AI model switched on, your question, your code on that exercise, the error it shows and your recurring mistake types are sent to the AI provider we use ([AI provider name]) to write a hint. Don't put personal details in the coach box.",
      "Some providers' free tiers may use what is sent to improve their products. We will say here which plan we use: [AI plan and data terms].",
    ],
  },
  {
    title: "Cookies and local storage",
    body: [
      "We use a sign-in cookie to keep you signed in and a language cookie (lf_lang) to remember English or Hindi. Your browser's local storage keeps your light or dark theme, which page tips you've closed, and interview answers in progress. We don't use advertising or tracking cookies.",
    ],
  },
  {
    title: "Who else handles your data",
    body: [
      "We only share data with services that help run the site: our hosting provider ([Hosting provider]), our database provider ([Database provider]), the AI provider above when the coach uses AI, our email provider for password reset mails ([Email provider]), and Sentry for error reports if it is switched on.",
      "Videos in lessons come from YouTube. Nothing loads from YouTube until you press play; after that, YouTube's own privacy policy applies to that video.",
      "We don't sell your data.",
    ],
  },
  {
    title: "How long we keep it",
    body: [
      "We keep your account and learning data while your account exists. Guest accounts that are never used again may be deleted after [period]. Server logs are kept for [period].",
    ],
  },
  {
    title: "Your rights",
    body: [
      "You can ask to see, correct or delete your data at any time by writing to [Contact email]. Deleting your account removes your progress, answers and coach messages.",
      "If you are in India, the Digital Personal Data Protection Act, 2023 gives you these rights and the right to name someone to act for you, and to complain to the Data Protection Board of India. Our grievance contact is [Grievance officer name, Contact email].",
      "If you are under 18, please use LogicForge with a parent's or guardian's consent.",
    ],
  },
  {
    title: "Changes",
    body: ["If this policy changes in a way that matters, we'll say so on the site before it takes effect."],
  },
];

export default async function PrivacyPage() {
  const session = await getServerSession();
  return (
    <LegalPage
      signedIn={Boolean(session)}
      title="Privacy policy"
      updated="[Date]"
      intro="This page says, in plain words, what LogicForge stores about you, why, who else sees it, and how to have it deleted."
      sections={SECTIONS}
    />
  );
}
