"use client";

import dynamic from "next/dynamic";

// Konum tercihi tarayıcıda (localStorage) → bileşen yalnızca istemcide çizilir.
const Nowcast = dynamic(() => import("./Nowcast"), {
  ssr: false,
  loading: () => <div style={{ height: 240 }} />,
});

export default function App() {
  return <Nowcast />;
}
