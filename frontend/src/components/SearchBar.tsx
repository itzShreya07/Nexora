import { useState } from "react";

interface SearchBarProps {
  onSearch: (query: string) => void;
}

export default function SearchBar({
  onSearch,
}: SearchBarProps) {
  const [query, setQuery] =
    useState("");

  function handleSearch() {
    if (!query.trim()) {
      return;
    }

    onSearch(query.trim());
  }

  return (
    <div
      style={{
        display: "flex",
        gap: "12px",
        marginBottom: "40px",
        alignItems: "center",
      }}
    >
      <input
        type="text"
        placeholder="Search transaction ID..."
        value={query}
        onChange={(e) =>
          setQuery(e.target.value)
        }
        onKeyDown={(e) => {
          if (e.key === "Enter") {
            handleSearch();
          }
        }}
        style={{
          flex: 1,
          height: "52px",
          padding: "0 18px",
          border: "1px solid #E5E7EB",
          borderRadius: "12px",
          background: "#FFFFFF",
          color: "#111827",
          fontSize: "15px",
          outline: "none",
          boxShadow:
            "0px 2px 6px rgba(0,0,0,0.05)",
        }}
      />

      <button
        onClick={handleSearch}
        style={{
          height: "52px",
          padding: "0 24px",
          background: "#2563EB",
          color: "#FFFFFF",
          border: "none",
          borderRadius: "12px",
          cursor: "pointer",
          fontWeight: "600",
          fontSize: "15px",
          boxShadow:
            "0px 4px 12px rgba(37,99,235,0.25)",
        }}
      >
        Search
      </button>
    </div>
  );
}