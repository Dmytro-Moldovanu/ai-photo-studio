import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

function Studio() {
  const [result, setResult] = useState('');
  const [busy, setBusy] = useState(false);

  const [photoUrl, setPhotoUrl] = useState('');
  useEffect(() => () => {
    if (photoUrl) URL.revokeObjectURL(photoUrl);
  }, [photoUrl]);

  async function prepare(event) {
    event.preventDefault();
    const generate = event.nativeEvent.submitter?.value === 'generate';
    const fields = new FormData(event.currentTarget);
    const scene = fields.get('scene').trim();
    if (!scene) {
      setResult('Введи опис кадру.');
      return;
    }
    setBusy(true);
    setResult('');
    try {
      const response = await fetch(generate ? '/api/images' : '/api/brief', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scene, lighting: fields.get('lighting') }),
      });
      if (!response.ok) {
        const error = await response.json();
        setResult(typeof error.detail === 'string' ? error.detail : 'Перевір опис кадру.');
        return;
      }
      if (generate) {
        setPhotoUrl(URL.createObjectURL(await response.blob()));
      } else {
        setResult((await response.json()).description);
      }
    } catch {
      setResult('Помилка з’єднання. Спробуй ще раз.');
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
      <button disabled={busy}>Підготувати опис</button>
      <button disabled={busy} value="generate">Згенерувати фото</button>
    </form>
    <output aria-live="polite">{busy ? 'Обробка запиту…' : result}</output>
    {photoUrl && <figure>
      <img src={photoUrl} alt="Згенероване фото" />
      <a href={photoUrl} download="studio-photo.png">Завантажити PNG</a>
    </figure>}
  </article>;
}

createRoot(document.getElementById('root')).render(<Studio />);
