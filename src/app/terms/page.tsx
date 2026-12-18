import type { Metadata } from "next";
import { LegalPage, type LegalSection } from "@/components/legal/LegalPage";
import { getServerSession } from "@/server/auth";

export const dynamic = "force-dynamic";

export const metadata: Metadata = {
  title: "Terms of use (draft) | LogicForge",
  description: "The rules for using LogicForge.",
};

const SECTIONS: LegalSection[] = [
  {
    title: "Who you're dealing with",
    body: ["LogicForge is run by [Company name], [Address]. Questions: [Contact email]."],
  },
  {
    title: "Using LogicForge",
    body: [
      "You can use LogicForge to learn: read lessons, solve exercises, run code in the practice editor and ask the coach for hints. Keep your sign-in details to yourself; you're responsible for what happens under your account.",
      "Don't try to break, overload or get around the site's limits, don't run code meant to attack our systems or anyone else's, and don't scrape or copy the lessons and questions in bulk.",
    ],
  },
  {
    title: "Your code and answers",
    body: [
      "What you write stays yours. You let us store it and run it to grade your work and show your progress.",
    ],
  },
  {
    title: "Our content",
    body: [
      "The lessons, questions, explanations and design are ours or used with permission. Videos belong to their creators and play through YouTube under YouTube's terms.",
    ],
  },
  {
    title: "The AI coach",
    body: [
      "Coach hints can be wrong. Check them against the lesson and your own tests. The coach is there to help you think, not to replace your own work.",
    ],
  },
  {
    title: "Paid plans",
    body: ["[Pricing, billing, renewal and refund terms go here once paid plans launch.]"],
  },
  {
    title: "No guarantees",
    body: [
      "We work to keep LogicForge accurate and online, but it's provided as it is. We can't promise it will be error-free or always available, or that it will get you a job or a grade. To the extent the law allows, our liability is limited to [limit].",
    ],
  },
  {
    title: "Ending your account",
    body: [
      "You can stop using LogicForge and ask us to delete your account at any time. We may suspend accounts that break these terms.",
    ],
  },
  {
    title: "Law and disputes",
    body: ["These terms are governed by the laws of India. Disputes go to the courts of [City]."],
  },
  {
    title: "Changes",
    body: ["If these terms change in a way that matters, we'll say so on the site before it takes effect."],
  },
];

export default async function TermsPage() {
  const session = await getServerSession();
  return (
    <LegalPage
      signedIn={Boolean(session)}
      title="Terms of use"
      updated="[Date]"
      intro="The rules for using LogicForge, in plain words."
      sections={SECTIONS}
    />
  );
}
