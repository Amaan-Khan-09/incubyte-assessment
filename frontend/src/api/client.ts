/** The only place the app talks to the network. */

export class ApiError extends Error {
  constructor(
    /** HTTP status, or 0 when the server could not be reached. */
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
  /** Called when the server rejects a token we sent. */
  onUnauthorized: () => void;
}

export type ApiRequest = <T>(path: string, options?: ApiOptions) => Promise<T>;

const GENERIC_MESSAGE = "Something went wrong. Please try again.";
const OFFLINE_MESSAGE = "Can't reach the server. Check your connection and try again.";

export function createApiClient({ baseUrl = "", getToken, onUnauthorized }: ApiClientConfig): ApiRequest {
  return async <T>(path: string, { method = "GET", body }: ApiOptions = {}): Promise<T> => {
    const token = getToken();
    const headers: Record<string, string> = {};
    if (body !== undefined) headers["Content-Type"] = "application/json";
    if (token) headers.Authorization = `Bearer ${token}`;

    let response: Response;
    try {
      response = await fetch(`${baseUrl}${path}`, {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body),
      });
    } catch {
      throw new ApiError(0, OFFLINE_MESSAGE);
    }

    const payload: unknown = await response.json().catch(() => null);
    if (response.ok) return payload as T;

    if (response.status === 401 && token) onUnauthorized();
    throw new ApiError(response.status, describe(payload));
  };
}

/** FastAPI sends `detail` as a sentence, or as a list for validation errors. */
function describe(payload: unknown): string {
  const detail = (payload as { detail?: unknown } | null)?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((item: { loc: (string | number)[]; msg: string }) => `${item.loc.at(-1)}: ${item.msg}`)
      .join("; ");
  }
  return GENERIC_MESSAGE;
}
