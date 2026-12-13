/** The facts of a booking, as labelled rows. */

export function BookingSummary({ rows }: { rows: [label: string, value: string | number][] }) {
  return (
    <dl className="my-5 divide-y divide-line border-y border-line text-sm">
      {rows.map(([label, value]) => (
        <div key={label} className="flex items-baseline justify-between gap-4 py-2.5">
          <dt className="text-muted">{label}</dt>
          <dd className="min-w-0 break-words text-right font-semibold">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
