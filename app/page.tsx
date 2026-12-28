'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';

type Champion = {
  id: number;
  name: string;
  roles: string[];
  damage_type: string;
  difficulty: number;
  patch_version: string;
  source_url: string;
  verified_at: string;
};

export default function Home() {
  const [query, setQuery] = useState("");
  const [champions, setChampions] = useState<Champion[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    setError("");

    fetch(
      `http://localhost:8000/api/champions?q=${encodeURIComponent(query)}`,
      { signal: controller.signal }
    )
      .then((response) => {
        if (!response.ok) throw new Error('Sunucu hatası');
        return response.json();
      })
      .then((data: Champion[]) => {
        setChampions(data);
      })
      .catch((err: Error) => {
        if (err.name !== 'AbortError') {
          setError(err.message || 'Veri çekilemedi');
        }
      });

    return () => controller.abort();
  }, [query]);

  return (
    <main style={{ maxWidth: 960, margin: '0 auto', padding: 20 }}>
      <h1>Wild Rift AI Pro Coach</h1>
      <p>Şampiyon veritabanı · Kaynağı doğrulanmış rehberler</p>

      <input
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="Şampiyon ara..."
        style={{ padding: 12, width: '100%', marginBottom: 20 }}
      />

      {error && <p>Bağlantı hatası: {error}</p>}
      {!error && champions.length === 0 && (
        <p>Bu aramada kayıtlı şampiyon bulunamadı.</p>
      )}

      {champions.map((champion) => (
        <article key={champion.id} style={{ borderBottom: '1px solid #eee', paddingBottom: 15, marginBottom: 15 }}>
          <h2>
            <Link href={`/champions/${champion.id}`}>
              {champion.name}
            </Link>
          </h2>
          <p>
            Roller: {champion.roles.join(', ')} | Zorluk: {champion.difficulty}
          </p>
          <small>
            Yama: {champion.patch_version} <a href={champion.source_url} target="_blank" rel="noopener noreferrer">Kaynak</a>
          </small>
        </article>
      ))}
    </main>
  );
}