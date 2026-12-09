const TOKEN_KEY = "intellihire.access_token";
const clearListeners = new Set<() => void>();

export const tokenStorage = {
  read(): string | null {
    return localStorage.getItem(TOKEN_KEY);
  },

  save(token: string): void {
    localStorage.setItem(TOKEN_KEY, token);
  },

  clear(): void {
    localStorage.removeItem(TOKEN_KEY);
    clearListeners.forEach((listener) => listener());
  },

  onClear(listener: () => void): () => void {
    clearListeners.add(listener);
    return () => {
      clearListeners.delete(listener);
    };
  },
};
