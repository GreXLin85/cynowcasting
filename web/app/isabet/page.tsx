import type { Metadata } from "next";
import AccuracyApp from "@/components/AccuracyApp";

export const metadata: Metadata = { title: "cynowcast — ne kadar isabetli?" };

export default function Page() {
  return (
    <main>
      <AccuracyApp />
    </main>
  );
}
