export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
  }
}

export interface ApiOptions {
  method?: string;
  body?: unknown;
}

export interface ApiClientConfig {
  baseUrl?: string;
  getToken: () => string | null;
  onUnauthorized: () => void;
}

export type ApiRequest = <T>(path: string, options?: ApiOptions) => Promise<T>;

export function createApiClient(_config: ApiClientConfig): ApiRequest {
  return () => Promise.reject(new Error("not implemented"));
}
