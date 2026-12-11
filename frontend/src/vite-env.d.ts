/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Address of a separately hosted API. Empty means the same origin. */
  readonly VITE_API_URL?: string;
}
