import { useCallback, useEffect, useState } from "react";
import { checkApiHealth } from "../services/api";

/**
 * Optional hook — verify Flask backend is reachable on mount.
 */
export function useApiHealth() {
  const [online, setOnline] = useState(null);
  const [checking, setChecking] = useState(true);

  const check = useCallback(async () => {
    setChecking(true);
    try {
      await checkApiHealth();
      setOnline(true);
    } catch {
      setOnline(false);
    } finally {
      setChecking(false);
    }
  }, []);

  useEffect(() => {
    check();
  }, [check]);

  return { online, checking, recheck: check };
}
