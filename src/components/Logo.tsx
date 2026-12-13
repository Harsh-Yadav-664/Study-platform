import Link from "next/link";

export function Logo({ href = "/" }: { href?: string }) {
  return (
    <Link href={href} className="font-display text-[23px] font-bold tracking-tight leading-none" aria-label="LogicForge home">
      Logic<span className="italic font-normal text-red">forge</span>
    </Link>
  );
}
