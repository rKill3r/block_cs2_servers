"""Run with: python test_block_cs2_servers.py (does not touch the firewall)."""
from block_cs2_servers import checked, commands, describe_changes, group_for, group_servers, ping


def pop(desc, geo, *ips):
    return {"desc": desc, "geo": geo, "relays": [{"ipv4": ip} for ip in ips]}


groups = group_servers({
    "sto": pop("Stockholm - Kista (Sweden)", [18, 59.3], "162.254.198.40", "162.254.198.41"),
    "sto2": pop("Stockholm - Bromma (Sweden)", [18, 59.3], "155.133.252.36"),
    "vie": pop("Vienna (Austria)", [16.2, 48.1], "146.66.155.70"),
    "dvie": pop("Datapacket Vienna (Austria)", [48.2, 16.4], "152.233.52.81", "152.233.52.82"),  # swapped, as in Valve's list
    "pekm": pop("Alibaba Cloud Beijing - Mobile (China)", [116.4, 39.9], "39.156.182.1", "39.156.182.5"),
    "hel": {"desc": "Hetzner Helsinki (Finland)", "geo": [24.9, 60.2]},
})
assert {group: cities for group, cities in groups.items() if cities} == {
    "Europe": {"Stockholm (Sweden)": {"codes": ["sto", "sto2"], "ranges": ["155.133.252.0/24", "162.254.198.0/24"],
                                      "relays": ["162.254.198.40", "162.254.198.41", "155.133.252.36"]},
               "Vienna (Austria)": {"codes": ["vie", "dvie"], "ranges": ["146.66.155.0/24", "152.233.52.80/30"],
                                    "relays": ["146.66.155.70", "152.233.52.81", "152.233.52.82"]}},
    "China": {"Beijing (China)": {"codes": ["pekm"], "ranges": ["39.156.182.0/29"],
                                  "relays": ["39.156.182.1", "39.156.182.5"]}},
}

for name, longitude, latitude, group in (
        ("Dallas (Texas)", -96.8, 32.8, "North America"), ("Lima (Peru)", -77, -12, "South America"),
        ("Dubai (United Arab Emirates)", 55.3, 25.3, "Middle East & Africa"), ("Singapore", 103.9, 1.4, "Asia"),
        ("Johannesburg (South Africa)", 28, -26.2, "Middle East & Africa"), ("Tokyo (Japan)", 139.7, 35.7, "Asia"),
        ("Guam", 144.8, 13.5, "Oceania"), ("Sydney (Australia)", 151.2, -33.9, "Oceania")):
    assert group_for(name, longitude, latitude) == group, name

# Names and ranges reach an admin netsh, so injected lines, bad ranges and an empty list must be refused
good = {"codes": ["x"], "ranges": ["1.2.3.0/24"], "relays": ["1.2.3.4"]}
for bad in ({"Asia": {'x"\nadvfirewall reset': good}}, {"Asia": {"x": {**good, "ranges": ["1.2.3.0/24\nreset"]}}},
            {"Asia": {"x": {**good, "ranges": []}}},
            {"Asia": {"x": {**good, "relays": ["valve.com"]}}}, {"Asia": {}}, {"Asia": {"x": good}, "China": {"x": good}}):
    try:
        checked(bad)
    except ValueError:
        continue
    raise AssertionError(bad)

old = {"Guam": {"relays": ["1.1.1.1", "1.1.1.2"]}, "Lima (Peru)": {"relays": ["2.2.2.2"]}}
assert describe_changes({}, old) == "IP list downloaded: 3 IPs in 2 cities."
reordered = {"Lima (Peru)": {"relays": ["2.2.2.2"]}, "Guam": {"relays": ["1.1.1.2", "1.1.1.1"]}}
assert describe_changes(old, reordered) == "IP list is already up to date: all 3 IPs in 2 cities are the same."
new = {"Guam": {"relays": ["1.1.1.1", "1.1.1.3", "1.1.1.4"]}, "Oslo (Norway)": {"relays": ["3.3.3.3"]}}
assert describe_changes(old, new) == ("IP list updated. IPs: 3 added, 2 removed, 1 unchanged. "
                                      "New cities: Oslo (Norway). Removed cities: Lima (Peru).")

assert commands({"Guam": []}) == 'advfirewall firewall delete rule name="Block CS2 Guam"\n'
assert commands({"Guam": ["1.2.3.0/24", "1.2.4.0/30"]}).splitlines() == [
    'advfirewall firewall delete rule name="Block CS2 Guam"',
    'advfirewall firewall add rule name="Block CS2 Guam" dir=in action=block protocol=udp remoteip=1.2.3.0/24,1.2.4.0/30',
    'advfirewall firewall add rule name="Block CS2 Guam" dir=out action=block protocol=udp remoteip=1.2.3.0/24,1.2.4.0/30',
]

assert ping("127.0.0.1") is not None
assert ping("192.0.2.1") is None  # reserved for documentation, never answers
print("ok")
