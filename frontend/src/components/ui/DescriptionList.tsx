import type { ReactNode } from "react";

export interface Description {
  term: string;
  details: ReactNode;
}

export function DescriptionList({ items }: { items: Description[] }) {
  return (
    <dl className="description-list">
      {items.map((item) => (
        <div key={item.term} className="description-list__item">
          <dt>{item.term}</dt>
          <dd>{item.details}</dd>
        </div>
      ))}
    </dl>
  );
}
