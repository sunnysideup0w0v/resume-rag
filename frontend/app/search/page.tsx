"use client";

import { useState } from "react";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [data, setData] = useState<any>(null);

  const search = async () => {
    const res = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL}/query?q=${query}`,
      { method: "POST" }
    );
    setData(await res.json());
  };

  return (
    <div style={{ padding: 40 }}>
      <input
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="React 3년 이상"
        style={{ width: "100%", padding: 8 }}
      />
      <button onClick={search} style={{ marginTop: 10 }}>
        검색
      </button>

      {data && (
        <>
          <h3>추천 사유</h3>
          <p>{data.answer}</p>

          <h4>근거</h4>
          {data.sources.map((s: string, i: number) => (
            <pre key={i}>{s}</pre>
          ))}
        </>
      )}
    </div>
  );
}
