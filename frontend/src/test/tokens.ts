/** A token shaped like the API's, expiring `seconds` from now. Not signed. */
export function fakeToken(seconds = 3600): string {
  const encode = (value: object) =>
    btoa(JSON.stringify(value)).replace(/=/g, "").replace(/\+/g, "-").replace(/\//g, "_");
  const exp = Math.floor(Date.now() / 1000) + seconds;
  return `${encode({ alg: "HS256" })}.${encode({ sub: "1", exp })}.signature`;
}
