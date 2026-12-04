import { Link } from 'react-router';

export default function NotFoundPage() {
  return (
    <section style={{ padding: 24 }}>
      <h1>Page not found</h1>
      <p>
        Nothing lives at this address. <Link to="/">Go to the start page</Link>.
      </p>
    </section>
  );
}
