
import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';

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

export default function ChampionDetail() {
  const params = useParams();
  const [champion, setChampion] = useState<Champion | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const controller = new AbortController();

    const fetchChampion = async () => {
      try {
        setLoading(true);
        const response = await fetch(`http://localhost:8000/api/champions/${params.id}`, { signal: controller.signal });
        if (!response.ok) throw new Error('Şampiyon bulunamadı');
        const data = await response.json();
        setChampion(data);
      } catch (err: any) {
        if (err.name !== 'AbortError') {
          setError(err.message || 'Bir hata oluştu');

        }
      } finally {
        setLoading(false);
      }
    };

    fetchChampion();
    return () => controller.abort();
  }, [params.id]);

  if (loading) return <div>Yükleniyor...</div>;
  if (error || !champion) return <div>{error || 'Şampiyon bulunamadı'}</div>;

  return (
    <main style={{ maxWidth: 960, margin: '0 auto', padding: 20 }}>
      <h1>{champion.name}</h1>
      <p>Roller: {champion.roles.join(', ')}</p>
      <p>Hasar Türü: {champion.damage_type}</p>
      <p>Zorluk Derecesi: {champion.difficulty}</p>
      <p>Yama Sürümü: {champion.patch_version}</p>
      <a href={champion.source_url} target="_blank" rel="noopener noreferrer">Kaynak</a>
    </main>
  );
}