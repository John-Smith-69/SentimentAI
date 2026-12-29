import { useCallback, useEffect, useState } from 'react';
import { HISTORY_LIMIT, deleteAnalysis, fetchHistory } from '../services/api';
import type { Analysis } from '../types';

export function useHistory() {
  const [items, setItems] = useState<Analysis[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    try { setItems(await fetchHistory()); setError(null); }
    catch (e) { setError((e as Error).message); }
    finally { setLoading(false); }
  }, []);
  useEffect(() => { reload(); }, [reload]);

  const remove = async (id: number) => {
    try { await deleteAnalysis(id); } finally { await reload(); }
  };

  // Le backend n'a pas de route « tout supprimer » : on supprime lot par lot.
  const clear = async () => {
    try {
      let batch = await fetchHistory();
      while (batch.length) {
        for (const a of batch) await deleteAnalysis(a.id);
        if (batch.length < HISTORY_LIMIT) break;
        batch = await fetchHistory();
      }
    } finally { await reload(); }
  };

  return { items, loading, error, reload, remove, clear };
}
