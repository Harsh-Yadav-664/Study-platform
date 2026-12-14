import Image from "next/image";
import { Logo } from "@/components/Logo";

const DIRECTIONS = [
  {
    id: "a-notebook",
    name: "A · Notebook",
    picked: true,
    why: "Warm paper, ruled lines, a serif headline and margin notes. It reads like a good teacher's notebook, not a dashboard, and it doesn't look like the purple-gradient sites every AI tool makes. Calm enough to study in for an hour.",
  },
  {
    id: "b-poster",
    name: "B · Poster",
    picked: false,
    why: "Loud type and hard blocks. Memorable on a landing page, but tiring inside a lesson where the code and the question need the attention.",
  },
  {
    id: "c-nightshift",
    name: "C · Night shift",
    picked: false,
    why: "A dark terminal look. Comfortable for coders already, but it looks like every other coding site and puts off the people who don't code yet.",
  },
];

export const metadata = { title: "Design directions · LogicForge" };

export default function DirectionsPage() {
  return (
    <div className="min-h-screen">
      <header className="border-b-[1.5px] border-ink">
        <div className="mx-auto max-w-[1100px] px-5 md:px-12 h-16 flex items-center">
          <Logo />
        </div>
      </header>
      <main className="mx-auto max-w-[1100px] px-5 md:px-12 py-12">
        <p className="kicker">Design directions</p>
        <h1 className="display text-[42px] mt-2">
          Three looks. <em>We picked the notebook.</em>
        </h1>
        <p className="mt-3 max-w-[640px] text-ink-2">
          Each was drawn as the same home screen, so they can be compared side by side. The app you are using is direction A.
        </p>
        <div className="mt-10 space-y-14">
          {DIRECTIONS.map((d) => (
            <section key={d.id}>
              <div className="flex items-baseline gap-3 border-b-[1.5px] border-ink pb-2">
                <h2 className="display text-[28px]">{d.name}</h2>
                {d.picked && <span className="tag">Chosen</span>}
              </div>
              <p className="mt-3 max-w-[720px]">{d.why}</p>
              <div className="mt-5 sheet p-2">
                <Image src={`/directions/${d.id}.png`} alt={`${d.name} mockup`} width={900} height={563} className="w-full h-auto" />
              </div>
            </section>
          ))}
        </div>
      </main>
    </div>
  );
}
