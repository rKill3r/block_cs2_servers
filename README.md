# CS2 Server Blocker

A small Windows app that blocks Counter-Strike 2 server regions you don't want to play on, using Windows Firewall.

![The app, with cities grouped by region, their pings, and a few cities blocked](screenshot.png)

- Block or unblock single cities, whole regions, or everything
- See your ping to every unblocked city
- Always uses Valve's current server list, downloaded each time the app opens

## Install

You need Windows 10 or 11 and Python 3 (developed with 3.12).

```
pip install "customtkinter>=6,<7" pillow certifi
```

## Use it

1. Start the app and accept the admin prompt. Changing the firewall needs admin rights.

   ```
   python block_cs2_servers.py
   ```

2. Tick the cities or regions you want to avoid and click **Block selected**.
3. Restart CS2.

### Good to know

- **Blocks stay after you close or delete the app.** Click **Unblock all** before you delete it.
- If you block every region, you can't play on official servers until you unblock some.
- The short codes, such as `maa2` or `fra`, are Valve's own names for its server locations.
- Ping is measured directly to Valve's servers, so the ping in the game can differ a little.

## How it works

The app reads Valve's public [server list](https://api.steampowered.com/ISteamApps/GetSDRConfig/v1/?appid=730) and adds two Windows Firewall rules for each blocked city, one for incoming and one for outgoing traffic. The rules are named `Block CS2 <city>`.

Only UDP is blocked, which is what the game uses. Steam's login servers share some of the same addresses but also work over TCP, so Steam should stay online.

When the app opens, or when you click **Update IP list**, blocked cities get Valve's latest addresses. A blocked city that is no longer on the list is unblocked, and the app tells you.

## Tests

These don't change your firewall:

```
python test_block_cs2_servers.py
```

## Build an exe

To share the app with someone who doesn't have Python, build it into a single file:

```
pip install pyinstaller
python build_exe.py
```

This creates `dist/CS2 Server Blocker.exe`, about 20 MB. It contains everything the app needs and asks for admin rights when it opens. Build it again after you change the code.

The exe is not signed, so Windows may warn about it or block it:

- **"Windows protected your PC":** click **More info**, then **Run anyway**.
- **Smart App Control (Windows 11):** this blocks unsigned apps, with no exception for a single app. Running the Python code instead may still work.
- **Antivirus programs** sometimes flag exe files built this way by mistake.

## Disclaimer

This is an unofficial fan project, not made or endorsed by Valve. Counter-Strike, Steam and the artwork used in the app belong to Valve Corporation.
