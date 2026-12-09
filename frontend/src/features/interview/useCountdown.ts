import { useEffect, useEffectEvent, useState } from "react";

interface CountdownSource {
  remaining_seconds: number | null;
}

interface Ticks {
  source: CountdownSource | undefined;
  elapsed: number;
}

export function useCountdown(source: CountdownSource | undefined, onTimeUp: () => void): number | null {
  const [ticks, setTicks] = useState<Ticks>({ source, elapsed: 0 });
  const startSeconds = source?.remaining_seconds ?? null;
  const elapsed = ticks.source === source ? ticks.elapsed : 0;
  const secondsLeft = startSeconds === null ? null : Math.max(startSeconds - elapsed, 0);
  const handleTimeUp = useEffectEvent(onTimeUp);

  useEffect(() => {
    if (startSeconds === null || startSeconds <= 0) return;
    const timer = window.setInterval(() => {
      setTicks((current) => ({ source, elapsed: current.source === source ? current.elapsed + 1 : 1 }));
    }, 1000);
    return () => window.clearInterval(timer);
  }, [source, startSeconds]);

  useEffect(() => {
    if (secondsLeft === 0) handleTimeUp();
  }, [secondsLeft, source]);

  return secondsLeft;
}
