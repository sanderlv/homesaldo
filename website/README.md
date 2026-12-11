# homesaldo.com and the live demo

What runs at [homesaldo.com](https://homesaldo.com) and [demo.homesaldo.com](https://demo.homesaldo.com/homesaldo): the website, and a real Home Assistant with HomeSaldo in a simulated house that every visitor can play with.

Both run in one LXC container with Docker:

| Container | What | Port |
|---|---|---|
| `homesaldo-website` | nginx with the static site from `site/` | 8080 |
| `homesaldo-demo` | Home Assistant with the config from `demo/config` | 8123 |

A reverse proxy (with TLS) sits in front of both.

## Files

```
site/                      the website (one page, Dutch and English, follows the browser language)
demo/config/
  configuration.yaml       visitors log in as the Demo user, without a password, only from public addresses
  secrets.yaml             the Demo user's ID (set-demo-user.sh fills it in)
  ui-lovelace.yaml         the Playground dashboard
  packages/demo_house.yaml the simulated house: sun, house, battery, car, boiler, air conditioner, scenarios, reset
  packages/demo_forecast.yaml  a solar forecast to play with
  packages/demo_guard.yaml the guard: puts back what a visitor is not meant to change
demo/homesaldo-demo-config.json  HomeSaldo's appliances for the demo (Settings > Backup > Import)
docker-compose.yml
install.sh                 installs Docker, copies everything to /opt/homesaldo and starts it
update-homesaldo.sh        puts the latest HomeSaldo release in the demo (needs internet in the container)
set-demo-user.sh           finds the user "Demo" and puts its ID in the config
save-clean-demo.sh         saves the current demo as the clean copy
reset-demo.sh              puts the clean copy back (every night at 04:00)
proxmox/homesaldo-sync.sh  keeps the container up to date from the Proxmox host
```

## Kept up to date from GitHub

The container may not go out to the internet. `proxmox/homesaldo-sync.sh` runs on the Proxmox host every 15 minutes instead:

- the container's way out must be closed: found open, it is closed again; and if the container can still reach the internet, you get an alert;
- a new HomeSaldo release goes into the demo, and its Home Assistant restarts;
- a change in `website/site` goes live on the website;
- every night at 03:00, updates for the container itself (apt, Docker included) and newer Home Assistant and nginx images. Only the downloading happens with the door open, for at most 5 minutes; installing happens after it is closed again, also when something fails. `homesaldo-sync.sh --images` does this at once, for example after a security update.

Every change to the demo's Home Assistant has a way back. It is stopped, its configuration is copied to `backup/config.tgz`, the change is made, and it is started and checked: it must answer, and its log may not say that something failed to set up. Was it fine before and is it not after, then the configuration and the version go back as they were, the failed configuration stays in `demo/config.failed`, and that version or release is skipped until there is a newer one. A Home Assistant version set by hand stays until `stable` is newer. A new nginx must still serve the website, or the previous one comes back. With less than 3 GB free the night is skipped.

Problems go to the log, `/var/log/homesaldo-sync.log`. Put a URL in `/var/lib/homesaldo-sync/webhook` to get them there as well, at most once a day per problem, as JSON `{"message": "..."}`: for example a Home Assistant webhook trigger that sends it to your phone.

It only copies files into the container; nothing from GitHub runs on the host. The demo's own configuration is left alone on purpose: a mistake there could break the login for visitors. Change that by hand, then run `set-demo-user.sh` and `save-clean-demo.sh`.

Install it once on the host:

```bash
curl -fsSL https://raw.githubusercontent.com/sanderlv/homesaldo/main/website/proxmox/homesaldo-sync.sh \
  -o /usr/local/sbin/homesaldo-sync.sh && chmod +x /usr/local/sbin/homesaldo-sync.sh
echo '*/15 * * * * root /usr/local/sbin/homesaldo-sync.sh >> /var/log/homesaldo-sync.log 2>&1' > /etc/cron.d/homesaldo-sync
/usr/local/sbin/homesaldo-sync.sh
```

Another container number than 103: put `HOMESALDO_CT=<number>` in front of the command in the cron line.

## Setting it up yourself

1. A Debian LXC in its own network (a DMZ), reachable only from the reverse proxy and your own network.
2. Unpack this folder in it and run `bash install.sh`.
3. Open Home Assistant from your own network, finish onboarding with your admin account, and add a user **Demo** (not an administrator).
4. Run `/opt/homesaldo/set-demo-user.sh`.
5. In Home Assistant, **Settings > System > Network**: turn on X-Forwarded-For with your reverse proxy as trusted proxy.
6. Install HomeSaldo's appliances from `demo/homesaldo-demo-config.json` (HomeSaldo, **Settings > Backup > Import configuration**), and switch them to live.
7. Run `/opt/homesaldo/save-clean-demo.sh`.
8. Close the container's way out (for Proxmox: the guest firewall with output policy DROP) and install the sync above.

## How it stays safe

- **Nothing real**: no devices, no passwords or tokens of a real house in this Home Assistant.
- **Visitors are not administrators**: they cannot change settings, integrations or users.
- **The guard** puts back at once what a visitor is not meant to change: HomeSaldo's switches and thresholds, the automations, the simulated devices, notifications and log levels. Playing with the playground and the modes stays free. It is made of template sensors, which have no off switch.
- **Fresh every night**, and after 20 minutes without play the demo puts the sliders and modes back by itself.
- **No way out**: the container cannot start any connection outside; answers to visitors do go back.
