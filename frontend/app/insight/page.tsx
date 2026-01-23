"use client";

import { useState } from "react";

export default function InsightPage() {
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<any>(null);
  const [sessionId] = useState(() => crypto.randomUUID());

  const analyze = async () => {
    const res = await fetch("http://localhost:8000/insight", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ q: query, session_id: sessionId, }),
    });

    setResult(await res.json());
  };

  return (
    <main style={{ padding: 40, maxWidth: 900, margin: "0 auto" }}>
      <h1>개발자 커리어 인사이트</h1>

      <textarea
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="나는 5년차 백엔드 개발자야..."
        style={{ width: "100%", height: 100 }}
      />

      <button onClick={analyze} style={{ marginTop: 12 }}>
        분석하기
      </button>

      {result && (
        <>
          <section>
            <h2>📊 평균 활용 수준</h2>
            <p style={{
              whiteSpace: 'pre-wrap'
            }}>{result.summary.analysis}</p>
          </section>

          <section>
            <h2>👩‍💻 참고 개발자</h2>
            {result.developers.map((dev: any) => (
              <div key={dev.email} className="card">
                <h3>{dev.name}</h3>
                <p>{dev.career}년차 · {dev.role}</p>
                <p>Node.js 수준: {dev.node_level}</p>
                <p>📧 {dev.email}</p>
              </div>
            ))}
          </section>
        </>
      )}
    </main>
  );
}
