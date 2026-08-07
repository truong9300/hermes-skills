# Incense Counter Pattern (In-Memory POST Counter)

A simple, zero-dependency counter for "thắp hương" (light incense) style interactions.

## API Route

```typescript
// src/app/api/counter/[id]/route.ts
const counts: Record<string, number> = {};

export async function POST(
  _request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params;
  counts[id] = (counts[id] || 0) + 1;
  return NextResponse.json({ id, count: counts[id] });
}

export async function GET(
  _request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params;
  return NextResponse.json({ id, count: counts[id] || 0 });
}
```

## Client Component

```typescript
'use client';
import { useState } from 'react';

export default function CounterButton({ itemId }: { itemId: string }) {
  const [count, setCount] = useState(0);
  const [animating, setAnimating] = useState(false);
  
  const handleClick = async () => {
    if (animating) return;
    setAnimating(true);
    try {
      const res = await fetch(`/api/counter/${itemId}`, { method: 'POST' });
      const data = await res.json();
      setCount(data.count);
    } catch { setCount(c => c + 1); }
    setTimeout(() => setAnimating(false), 1500);
  };
  
  return (
    <button onClick={handleClick} disabled={animating}>
      🪔 {count} nén hương
    </button>
  );
}
```

## Limitations
- **In-memory only** — resets on server restart/scale-to-zero
- **No persistence** — use Vercel KV, SQLite, or Supabase for production
- **Per-instance** — each serverless function has its own memory; use external storage for multi-region
