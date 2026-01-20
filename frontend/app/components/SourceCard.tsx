type Props = {
  source: string;
  page: number;
  filePath: string;
};

export default function SourceCard({ source, page, filePath }: Props) {
  return (
    <div
      style={{
        border: "1px solid #e5e7eb",
        borderRadius: 12,
        padding: 16,
        marginBottom: 12,
        background: "#fff",
        boxShadow: "0 4px 10px rgba(0,0,0,0.05)",
      }}
    >
      <div style={{ fontWeight: 600 }}>📄 {filePath}</div>
      <div style={{ color: "#6b7280", fontSize: 14 }}>
        출처: {source} · page {page}
      </div>
    </div>
  );
}
