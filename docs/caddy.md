# Caddy

The app is published on `127.0.0.1` only, so other devices reach it through Caddy, which also takes care of HTTPS.

Unlike most self-hosted projects, this app is **public, without a Caddy password**. It has its own login (username and key), and
the HTTP API uses `Authorization: Bearer <key>`. Caddy's `basic_auth` uses that same header, so a password in front of the API
would refuse every API call. If you ever add one, leave `/api/*` out of it.

## Caddy on the host

```caddyfile
mtg.example.com {
	reverse_proxy 127.0.0.1:3000
}
```

Use the `APP_PORT` from `.env` if you changed it. For a `*.ts.net` name, Caddy gets the certificate from Tailscale by itself.

## Caddy in Compose

A `docker-compose.override.yml` beside `docker-compose.yml` (Compose picks it up by itself; add it to `COMPOSE_FILE` if you set
that variable) adds Caddy and takes away the app's own port:

```yaml
services:
  app:
    ports: !reset []

  caddy:
    image: caddy:2.11.9-alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
    depends_on:
      app:
        condition: service_healthy
    restart: unless-stopped

volumes:
  caddy_data:
```

With the Caddyfile pointing at the service name:

```caddyfile
mtg.example.com {
	reverse_proxy app:3000
}
```
