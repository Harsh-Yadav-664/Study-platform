import React from "react";
import { getPublicChallenges } from "@/server/challenges";
import { LogicForgeApp } from "@/components/LogicForgeApp";

export default function HomePage() {
  // Server-side projection: reference solutions and hidden tests are never shipped in initial page props.
  const publicChallenges = getPublicChallenges();
  return <LogicForgeApp initialChallenges={publicChallenges} />;
}
