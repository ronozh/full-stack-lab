// A tiny wrapper around the browser's fetch(): builds the query string, checks the HTTP
// status (fetch does NOT throw on 4xx/5xx by itself) and parses JSON.

export type QueryParams = Record<string, string | number | null | undefined>;

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

/** { page: 1, name: '', brand: undefined } -> "page=1" (empty values are left out). */
export function toQueryString(params: QueryParams): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== '') search.set(key, String(value));
  }
  return search.toString();
}

export async function getJson<T>(
  path: string,
  params: QueryParams = {},
  signal?: AbortSignal,
): Promise<T> {
  const query = toQueryString(params);
  // Relative URL: the browser calls the Vite dev server, which proxies /api to FastAPI.
  const response = await fetch(query ? `${path}?${query}` : path, { signal });
  if (!response.ok) {
    throw new ApiError(response.status, await readErrorMessage(response));
  }
  return (await response.json()) as T;
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const body = await response.json();
    // FastAPI validation errors look like { detail: [{ msg: "...", ... }] }
    if (Array.isArray(body.detail))
      return body.detail.map((d: { msg: string }) => d.msg).join('; ');
    if (typeof body.detail === 'string') return body.detail;
  } catch {
    // body was not JSON: fall through
  }
  return `Request failed with status ${response.status}`;
}
