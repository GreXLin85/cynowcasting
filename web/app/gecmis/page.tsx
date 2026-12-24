import type { Metadata } from "next";
import HistoryApp from "@/components/HistoryApp";

export const metadata: Metadata = { title: "cynowcast — geçmiş tahminler" };

export default function Page() {
  return (
    <main>
      <HistoryApp />
    </main>
  );
}
