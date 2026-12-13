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

## Caddy in its own Compose project, on a shared network

This is how the Pi runs it: one Caddy container serves several projects, through a Docker network they share. A
`docker-compose.override.yml` beside `docker-compose.yml` (gitignored, because it belongs to that one machine; every `make`
command picks it up) adds the app to that network:

```yaml
services:
  app:
    networks:
      default: {}
      caddy:
        aliases: [mtg-card-viewer]
    ports: !reset [] # optional: Caddy needs no published port

networks:
  caddy:
    external: true
```

Keep `default` in the list, so the app can still reach a database in this project. The alias gives Caddy a name that no other
project on the network uses; plain `app` could also be another project's service:

```caddyfile
mtg.example.com {
	reverse_proxy mtg-card-viewer:3000
}
```

`COMPOSE_FILE` in `.env` stops Compose from loading the override by itself, so leave it unset on the Pi.
