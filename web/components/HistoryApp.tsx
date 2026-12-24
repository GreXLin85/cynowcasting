"use client";

import dynamic from "next/dynamic";

const History = dynamic(() => import("./History"), { ssr: false, loading: () => <div style={{ height: 320 }} /> });

export default function HistoryApp() {
  return <History />;
}
