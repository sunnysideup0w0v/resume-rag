"use client";

import { useState } from "react";
import SourceCard from "./components/SourceCard";

type Source = {
  source: string;
  page: number;
  file_path: string;
};

export default function Home() {
  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<Source[]>([]);
  const [loading, setLoading] = useState(false);

  const search = async () => {
    if (!query) return;

    setLoading(true);
    setAnswer("");
    setSources([]);

    const res = await fetch(
      `http://localhost:8000/search?q=${encodeURIComponent(query)}`
    );
    const data = await res.json();

    setAnswer(data.answer);
    setSources(data.sources);
    setLoading(false);
  };

  const uniqueSources = Array.from(
    new Map(sources.map(s => [`${s.source}-${s.page}`, s])).values()
  );

  return (
    <main style={{ padding: 40, maxWidth: 800, margin: "0 auto" }}>
      <h1>이력서 검색</h1>

      <input
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="예: React 경험 있는 프론트엔드 개발자"
        style={{ width: "100%", padding: 12, fontSize: 16 }}
      />

      <button
        onClick={search}
        disabled={loading}
        style={{ marginTop: 12, padding: 10 }}
      >
        {loading ? "검색 중..." : "검색"}
      </button>

      {loading && <p>🔍 이력서를 분석 중입니다...</p>}

      {answer && (
        <section style={{ marginTop: 32 }}>
          <h2>💡 검색 결과 요약</h2>
          <div
            style={{
              background: "#f9fafb",
              padding: 20,
              borderRadius: 12,
              marginTop: 12,
              lineHeight: 1.6,
            }}
          >
            {answer}
          </div>
        </section>
      )}

      {uniqueSources.length > 0 && (
        <section style={{ marginTop: 32 }}>
          <h3>📂 참고한 이력서</h3>

          {uniqueSources.map((s, i) => (
            <SourceCard
              key={i}
              source={s.source}
              page={s.page}
              filePath={s.file_path}
            />
          ))}
        </section>
      )}
    </main>
  );
}
