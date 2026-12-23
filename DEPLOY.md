# Deploy Plant Seeds Cook

Production runs on `g-unit`, the home server that also runs antdunks and Drop Your Beat, as its own Docker Compose project. A Cloudflare Tunnel carries visitors in, so the home network has no open ports.

```text
browser ──HTTPS──► Cloudflare ──tunnel──► cloudflared on g-unit ──► 127.0.0.1:8082
                                                                        │
  web   gunicorn serving the Flask app, port 5000 in the container  ◄──┘
```

**Moved off Render on 2026-12-12.** Render's `psc-web-services` has been suspended since 2026-12-21 and is still to be deleted. [Move from Render](#move-from-render) has the steps and what is left.

| | |
|---|---|
| Folder on g-unit | `~/psc-website` |
| Compose project | `psc`, one container: `psc-web` |
| Port cloudflared reaches | `127.0.0.1:8082`. antdunks has 8080 and Drop Your Beat 8081. |
| Tunnel | `antdunks`, shared with antdunks and Drop Your Beat |
| Address | `https://www.plantseedscook.com`. `app.py` redirects the bare domain there. |
| Data | None. Pages come from `content/*.py` and `templates/`, so there is nothing to back up. |
| Cloudflare | SSL/TLS → Edge Certificates → **Always Use HTTPS** is on, because the app speaks plain HTTP behind the tunnel. Caching → Configuration → **Browser Cache TTL** is "Respect Existing Headers", so the app's own headers reach browsers: `no-cache` on CSS and JS, so a deploy shows on the next page load, and one day on images. Give a changed image a new file name to show it sooner. |

---

## Everyday commands

Run them in `~/psc-website`.

| Task | Command |
|---|---|
| Deploy the latest `main` | `bash scripts/deploy.sh` |
| What is running | `docker compose ps` |
| Access log | `docker compose logs -f --tail 100 web` |
| Health | `curl -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8082/` |

`deploy.sh` fast-forwards to `origin/main`, rebuilds the image, restarts the container and waits until the site answers. To roll back, check out the earlier commit and run `bash scripts/deploy.sh --no-pull`.

---

## First-time setup on g-unit

1. **Clone.** The repo is public, so no deploy key is needed.

   ```bash
   git clone https://github.com/Gil-Gaitan/PSC-website.git ~/psc-website
   ```

2. **Check that port 8082 is free.** `ss -tlnH 'sport = :8082'` prints nothing when it is. If something holds it, put `WEB_PORT=<port>` in `~/psc-website/.env` and use that port wherever this file says 8082.
3. **Build and start.** In `~/psc-website`, run `bash scripts/deploy.sh`. It ends with `OK: <commit> is live on 127.0.0.1:8082`. The container restarts on its own after a reboot (`restart: unless-stopped`).

---

## Tunnel routes

The `antdunks` tunnel is locally managed. Its routes are the `ingress` rules in `/etc/cloudflared/config.yml` on `g-unit`; the Cloudflare dashboard only shows them. Each hostname needs an ingress rule on `g-unit` and a DNS record in the `plantseedscook.com` zone.

To add a hostname, here `next.plantseedscook.com`:

1. On `g-unit`, back up the config and add the rule above the final `- service: http_status:404`, which must stay last. Then check it and restart the tunnel. The restart takes every site on the tunnel offline for a few seconds.

   ```bash
   sudo cp /etc/cloudflared/config.yml /etc/cloudflared/config.yml.bak-$(date -u +%Y%m%dT%H%M%S)
   sudo sed -i 's|^  - service: http_status:404$|  - hostname: next.plantseedscook.com\n    service: http://localhost:8082\n  - service: http_status:404|' /etc/cloudflared/config.yml
   sudo cloudflared --config /etc/cloudflared/config.yml tunnel ingress validate
   sudo cloudflared --config /etc/cloudflared/config.yml tunnel ingress rule https://next.plantseedscook.com
   sudo systemctl restart cloudflared
   ```

   `ingress rule` prints the rule the hostname matches, counted from 0. Its service must be `http://localhost:8082`.

2. Cloudflare dashboard → `plantseedscook.com` → DNS → Records → Add record: type `CNAME`, name `next`, target `<tunnel-id>.cfargotunnel.com`, **Proxied**. The tunnel ID is on the first line of `/etc/cloudflared/config.yml`. The records list then shows the record as type Tunnel.

To remove a hostname: delete its two lines with `sudoedit /etc/cloudflared/config.yml`, run `ingress validate`, restart cloudflared, and delete its DNS record.

---

## Move from Render

This is done once. Steps 1 to 4 were done on 2026-12-12; step 5 is what is left.

1. **Move DNS to Cloudflare.** Done. Cloudflare imported all 13 of SiteGround's records, every one set to DNS only, and the nameservers at SiteGround now point at Cloudflare.
   - The zone also carries the domain's Fastmail email: MX records for the apex and for `*`, the SPF record, the `fm1`, `fm2` and `fm3._domainkey` CNAMEs and `_dmarc`. Never proxy or delete them.
   - The import set some records to Proxied, the DKIM CNAMEs among them. A proxied DKIM record breaks mail signing, so check every record's proxy status before switching nameservers.
   - Resolvers may keep the old nameservers for up to 48 hours, so some can ask SiteGround until 2026-12-15. Its zone still holds the old records, pointing at Render; leave it alone.
2. **Set up `g-unit`** as in [First-time setup](#first-time-setup-on-g-unit). Done.
3. **Rehearse** on `next.plantseedscook.com`, added as in [Tunnel routes](#tunnel-routes). Done, then removed again.
   - Every page and asset matched the live site byte for byte.
   - On `g-unit`, `curl -sI -H 'Host: plantseedscook.com' http://127.0.0.1:8082/team` shows `301` and `location: https://www.plantseedscook.com/team`.
4. **Cut over.** Done. There is no data to copy.
   1. On `g-unit`, add ingress rules for `plantseedscook.com` and `www.plantseedscook.com` as in step 1 of [Tunnel routes](#tunnel-routes): run the `sed` line once per hostname, then validate and restart once. Visitors see no change yet, because DNS still points at Render.
   2. In Cloudflare DNS, edit the `CNAME www` record: target `<tunnel-id>.cfargotunnel.com`, **Proxied**. Edit the `A @` record the same way, changing its type to `CNAME` in the edit form; Cloudflare replaces the record in one save, so there is no gap. Cloudflare flattens the CNAME at the apex. Leave the email records alone.
   3. Check:
      - `curl -sI https://www.plantseedscook.com` shows `server: cloudflare` and no `rndr-id` header.
      - `curl -sI https://plantseedscook.com` shows `301` to `https://www.plantseedscook.com/`.
      - `curl -sI http://www.plantseedscook.com` redirects to `https://`.
      - `docker compose logs --tail 20 web` shows your requests.
   4. Remove the `next` hostname as in [Tunnel routes](#tunnel-routes).
   - To undo, as long as the Render service has not been deleted: resume it (Settings → Resume Web Service), then point the two records back at Render (`A @ 216.24.57.1` and `CNAME www psc-web-services.onrender.com`, DNS only). The ingress rules can stay.
5. **Clean up.**
   - Render: `psc-web-services` was suspended on 2026-12-21. It had to stay up until 2026-12-15, while some resolvers could still send visitors there. Still to do: delete it after a few quiet days (Settings → Delete Web Service). Deleting is permanent and ends the undo in step 4.
   - DNS: `ftp`, a CNAME to the apex left over from SiteGround, was deleted on 2026-12-12. Cloudflare had flagged it as exposing an address behind a proxied record. `ssh` came across as it was and is kept for now; delete it once you know nothing uses it.

---

## When something is wrong

| Symptom | Check |
|---|---|
| Cloudflare shows 502 or "Bad gateway" | `docker compose ps` and `curl -I http://127.0.0.1:8082/`. `sudo cloudflared --config /etc/cloudflared/config.yml tunnel ingress rule https://www.plantseedscook.com` must show `http://localhost:8082`. |
| A hostname returns a bare 404 | Its ingress rule is missing, or sits below the final `http_status:404` rule. |
| A CSS, JS or image file returns 404 right after a route was added | Cloudflare cached the tunnel's earlier 404 for a few minutes (`cf-cache-status: HIT`). Wait, or Caching → Configuration → Purge Cache → Custom Purge with the file's URL. |
| `deploy.sh` stops while waiting for `psc-web` | `docker compose logs --tail 50 web` |
| Mail to the domain stops arriving | Cloudflare → DNS → Records: the MX, SPF, DKIM and DMARC records must be there and set to DNS only. |
