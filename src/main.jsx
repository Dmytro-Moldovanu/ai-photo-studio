import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

function Studio() {
  const [result, setResult] = useState('');
  const [busy, setBusy] = useState(false);

  async function prepare(event) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    const scene = fields.get('scene').trim();
    if (!scene) {
      setResult('Введи опис кадру.');
      return;
    }
    setBusy(true);
    setResult('');
    try {
      const response = await fetch('/api/brief', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scene, lighting: fields.get('lighting') }),
      });
      if (!response.ok) throw new Error('Request failed');
      setResult((await response.json()).description);
    } catch {
      setResult('Не вдалося підготувати опис. Спробуй ще раз.');
    } finally {
      setBusy(false);
    }
  }

  return <article>
    <h1>AI Photo Studio</h1>
    <form onSubmit={prepare}>
      <label>Опис кадру<textarea name="scene" required maxLength={800} rows={4} placeholder="Велосипед біля кав’ярні в Аугсбурзі після дощу" /></label>
      <label>Освітлення<select name="lighting">
        <option>Денне світло</option><option>Золота година</option><option>Студійне світло</option>
      </select></label>
      <button disabled={busy}>{busy ? 'Готуємо…' : 'Підготувати опис'}</button>
    </form>
    <output aria-live="polite">{result}</output>
  </article>;
}

createRoot(document.getElementById('root')).render(<Studio />);
