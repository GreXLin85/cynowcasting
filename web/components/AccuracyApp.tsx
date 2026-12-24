"use client";

import dynamic from "next/dynamic";

const Accuracy = dynamic(() => import("./Accuracy"), { ssr: false, loading: () => <div style={{ height: 240 }} /> });

export default function AccuracyApp() {
  return <Accuracy />;
}
