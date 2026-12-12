import React from "react";
import { getServerSession, isAuthConfigured } from "@/server/auth";
import { getPublicChallenges } from "@/server/challenges";
import { loadLearnerStateFromDb } from "@/server/db/queries";
import { LogicForgeApp } from "@/components/LogicForgeApp";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const [publicChallenges, session] = await Promise.all([
    Promise.resolve(getPublicChallenges()),
    getServerSession(),
  ]);

  const initialUser = session?.user
    ? {
        id: session.user.id,
        name: session.user.name,
        email: session.user.email,
        image: session.user.image,
      }
    : null;

  const initialState = initialUser
    ? await loadLearnerStateFromDb(initialUser.id)
    : null;

  return (
    <LogicForgeApp
      initialChallenges={publicChallenges}
      initialUser={initialUser}
      initialState={initialState}
      authConfigured={isAuthConfigured()}
    />
  );
}
